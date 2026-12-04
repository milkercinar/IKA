#!/usr/bin/env python3
"""R17 calibration and viewing tool (Oğuzhan, 2026-12-04: LiDAR-camera pairing + all cameras as one 360 camera).

Tabs:
  Eşleştirme  - one camera at a time: its image with the LiDAR points projected onto it (coloured by range),
                six sliders that correct the camera's mounting (rotation deg, translation cm in its own frame),
                the live alignment score (mean pixel distance of LiDAR silhouettes to image edges; lower is
                better), "Otomatik ince ayar" (edge alignment, rotation only), "Tüm düzeni ayarla" (every camera:
                edges, then cameras with a flat edge minimum photometrically against the anchors; ticked cameras
                in the list are the anchors, none ticked = automatic choice) and save.
  360° görünüm - every calibrated camera as one very wide camera around the LiDAR (equirectangular), LiDAR
                points optionally drawn on top, so a wrong camera shows as a seam or a doubled object.
  Renkli bulut - the LiDAR scan painted from the best camera, with how much of it got a colour.
Works on any dataset directory (rover_colorization/dataset.py): simulation colour yard or the real tank.
Usage: hemicolor_gui.py DATASET_DIR [--screenshot OUT_PREFIX]   (--screenshot renders each tab and exits)
"""

import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

from PyQt5 import QtCore, QtGui, QtWidgets  # noqa: E402

from rover_colorization import calibrate, colorize, panorama  # noqa: E402
from rover_colorization.dataset import Dataset  # noqa: E402


def to_qimage(img: np.ndarray) -> QtGui.QImage:
    img = np.ascontiguousarray(img)
    h, w = img.shape[:2]
    return QtGui.QImage(img.data, w, h, 3 * w, QtGui.QImage.Format_RGB888).copy()


def range_colors(r: np.ndarray) -> np.ndarray:
    """Near = red, far = blue (0.5 .. 15 m, log scale)."""
    t = np.clip((np.log(np.clip(r, 0.5, 15)) - np.log(0.5)) / (np.log(15) - np.log(0.5)), 0, 1)
    return (np.stack([1 - t, 0.5 * np.sin(np.pi * t), t], 1) * 255).astype(np.uint8)


def overlay(image, uv, colors, radius=1):
    out = image.copy()
    h, w = out.shape[:2]
    u = np.round(uv[:, 0]).astype(int)
    v = np.round(uv[:, 1]).astype(int)
    for du in range(-radius, radius + 1):
        for dv in range(-radius, radius + 1):
            uu, vv = u + du, v + dv
            ok = (uu >= 0) & (uu < w) & (vv >= 0) & (vv < h)
            out[vv[ok], uu[ok]] = colors[ok]
    return out


class ImageView(QtWidgets.QLabel):
    def __init__(self):
        super().__init__()
        self.setAlignment(QtCore.Qt.AlignCenter)
        self.setMinimumSize(480, 300)
        self._img = None

    def set_image(self, img):
        self._img = to_qimage(img)
        self._rescale()

    def resizeEvent(self, e):
        self._rescale()
        super().resizeEvent(e)

    def _rescale(self):
        if self._img is not None:
            self.setPixmap(QtGui.QPixmap.fromImage(self._img).scaled(self.size(), QtCore.Qt.KeepAspectRatio,
                                                                      QtCore.Qt.SmoothTransformation))


SLIDERS = [("Yuvarlanma (°)", 0, 5.0), ("Yunuslama (°)", 1, 5.0), ("Sapma (°)", 2, 5.0),
           ("x (cm)", 3, 10.0), ("y (cm)", 4, 10.0), ("z (cm)", 5, 10.0)]


class Tool(QtWidgets.QMainWindow):
    def __init__(self, ds: Dataset):
        super().__init__()
        self.ds = ds
        self.base = dict(ds.cameras)                         # calibration as loaded
        self.corr = {n: np.zeros(6) for n in ds.cameras}     # per-camera correction (deg, deg, deg, m, m, m)
        self.edges = calibrate.lidar_edges(ds.organized(), T_base_lidar=ds.T_base_lidar,
                                           self_box_xy=ds.meta.get("self_box_xy"))
        self.dist = {}
        self.setWindowTitle(f"İKA R17 — LiDAR–kamera kalibrasyonu ve 360° görünüm — {os.path.basename(ds.path)}")
        tabs = QtWidgets.QTabWidget()
        self.setCentralWidget(tabs)
        tabs.addTab(self._pair_tab(), "Eşleştirme")
        tabs.addTab(self._pano_tab(), "360° görünüm")
        tabs.addTab(self._cloud_tab(), "Renkli bulut")
        self.tabs = tabs
        tabs.currentChanged.connect(self._tab_changed)
        self.resize(1400, 860)
        self._camera_changed()

    # current calibration
    def camera(self, n):
        c = self.corr[n]
        return self.base[n].with_extrinsic(calibrate.perturb(self.base[n].T_lidar_cam, c[:3], c[3:]))

    def cameras(self):
        return {n: self.camera(n) for n in self.base if n in self.ds.images}

    # ---- pairing tab
    def _pair_tab(self):
        w = QtWidgets.QWidget()
        lay = QtWidgets.QHBoxLayout(w)
        side = QtWidgets.QVBoxLayout()
        self.cam_list = QtWidgets.QListWidget()
        for n in self.ds.cameras:
            it = QtWidgets.QListWidgetItem(n)
            it.setFlags(it.flags() | QtCore.Qt.ItemIsUserCheckable)
            it.setCheckState(QtCore.Qt.Unchecked)
            self.cam_list.addItem(it)
        self.cam_list.setCurrentRow(0)
        self.cam_list.currentRowChanged.connect(self._camera_changed)
        side.addWidget(QtWidgets.QLabel("Kamera (işaretli = dayanak; hiçbiri işaretli değilse otomatik)"))
        side.addWidget(self.cam_list)
        self.sliders = []
        for label, i, rng in SLIDERS:
            s = QtWidgets.QSlider(QtCore.Qt.Horizontal)
            s.setRange(-int(rng * 20), int(rng * 20))                      # 0.05 deg / 0.05 cm steps
            s.valueChanged.connect(self._slider_moved)
            lab = QtWidgets.QLabel(label)
            side.addWidget(lab)
            side.addWidget(s)
            self.sliders.append((s, lab, label, i))
        self.score = QtWidgets.QLabel("")
        self.score.setWordWrap(True)
        side.addWidget(self.score)
        auto = QtWidgets.QPushButton("Otomatik ince ayar (kenar hizalama)")
        auto.clicked.connect(self._auto)
        rig = QtWidgets.QPushButton("Tüm düzeni ayarla (dayanak + fotometrik)")
        rig.clicked.connect(self._auto_rig)
        reset = QtWidgets.QPushButton("Sıfırla")
        reset.clicked.connect(self._reset)
        save = QtWidgets.QPushButton("Kalibrasyonu kaydet")
        save.clicked.connect(self._save)
        for b in (auto, rig, reset, save):
            side.addWidget(b)
        side.addStretch(1)
        self.status = QtWidgets.QLabel("")
        self.status.setWordWrap(True)
        side.addWidget(self.status)
        panel = QtWidgets.QWidget()
        panel.setLayout(side)
        panel.setMaximumWidth(400)
        lay.addWidget(panel)
        self.pair_view = ImageView()
        lay.addWidget(self.pair_view, 1)
        return w

    def current(self):
        item = self.cam_list.currentItem()
        return item.text() if item else next(iter(self.ds.cameras))

    def _camera_changed(self, *_):
        n = self.current()
        c = self.corr[n]
        for s, lab, label, i in self.sliders:
            s.blockSignals(True)
            s.setValue(int(round((c[i] if i < 3 else c[i] * 100) * 20)))
            s.blockSignals(False)
        self._update_pair()

    def _slider_moved(self, *_):
        n = self.current()
        for s, lab, label, i in self.sliders:
            v = s.value() / 20.0
            self.corr[n][i] = v if i < 3 else v / 100.0
            lab.setText(f"{label}: {v:+.2f}")
        self._update_pair()

    def _update_pair(self):
        n = self.current()
        if n not in self.ds.images:
            self.status.setText(f"{n}: görüntü yok")
            return
        cam = self.camera(n)
        img = self.ds.images[n]
        pts = self.ds.points
        uv, rng, inside = cam.project(pts)
        view = img
        m = self.ds.masks.get(n)
        if m is not None:                                    # rover body: tinted, not used for colours or fit
            view = img.copy()
            view[m] = (0.5 * view[m] + 0.5 * np.array([255, 0, 255])).astype(np.uint8)
        view = overlay(view, uv[inside], range_colors(rng[inside]), radius=max(1, img.shape[1] // 900))
        euv, _, ein = cam.project(self.edges)
        view = overlay(view, euv[ein], np.tile(np.array([[255, 255, 255]], np.uint8), (int(ein.sum()), 1)),
                       radius=max(1, img.shape[1] // 600))
        self.pair_view.set_image(view)
        if n not in self.dist:
            self.dist[n] = calibrate.edge_distance(img, mask=self.ds.masks.get(n))
        cost = calibrate.alignment_cost(cam, self.edges, self.dist[n], mask=self.ds.masks.get(n))
        self.score.setText(f"<b>{n}</b><br>Hizalama puanı: <b>{cost:.2f} px</b> (LiDAR siluetinin görüntü kenarına "
                           f"ortalama uzaklığı; küçük iyi)<br>Görüntüye düşen LiDAR noktası: {int(inside.sum())}<br>"
                           "Noktalar uzaklığa göre renkli (yakın kırmızı, uzak mavi); beyaz = LiDAR silueti; "
                           "mor = araç gövdesi maskesi (renk ve hizalamada kullanılmaz).")

    def _auto(self):
        n = self.current()
        cam = self.camera(n)
        fixed, c0, c1 = calibrate.refine(cam, self.edges, self.ds.images[n], mask=self.ds.masks.get(n))
        self._set_from(n, fixed)
        self.status.setText(f"{n}: ince ayar {c0:.2f} → {c1:.2f} px")
        self._camera_changed()

    def _set_from(self, n, cam):
        """Slider values (correction in the camera's own frame) that give this camera."""
        from scipy.spatial.transform import Rotation
        D = np.linalg.inv(self.base[n].T_lidar_cam) @ cam.T_lidar_cam
        self.corr[n][:3] = Rotation.from_matrix(D[:3, :3]).as_euler("ZYX", degrees=True)[::-1]
        self.corr[n][3:] = D[:3, 3]

    def _auto_rig(self):
        ticked = [self.cam_list.item(i).text() for i in range(self.cam_list.count())
                  if self.cam_list.item(i).checkState() == QtCore.Qt.Checked]
        fixed, rep = calibrate.refine_rig(self.cameras(), self.edges, self.ds.points, self.ds.images,
                                          masks=self.ds.masks, anchors=ticked or None)
        for n, cam in fixed.items():
            self._set_from(n, cam)
        word = {"photometric": "fotometrik", "unobservable": "gözlenemez (yerinde bırakıldı)", "edge": "kenar"}
        lines = [f"{n}: {'dayanak' if r['anchor'] else word[r['method']]}"
                 f" (keskinlik {r['edge_quality']:.3f})" for n, r in rep.items()]
        self.status.setText("Tüm düzen: " + "; ".join(lines))
        self._camera_changed()

    def _reset(self):
        self.corr[self.current()] = np.zeros(6)
        self._camera_changed()

    def _save(self):
        out = self.ds.save_calibration(self.cameras(), os.path.join(self.ds.path, "calibration_tool.yaml"),
                                       note="saved by hemicolor_gui")
        self.status.setText(f"Kaydedildi: {out}")

    # ---- 360 tab
    def _pano_tab(self):
        w = QtWidgets.QWidget()
        lay = QtWidgets.QVBoxLayout(w)
        row = QtWidgets.QHBoxLayout()
        self.pano_lidar = QtWidgets.QCheckBox("LiDAR noktalarını üstüne çiz")
        self.pano_lidar.stateChanged.connect(lambda *_: self._update_pano())
        self.pano_src = QtWidgets.QCheckBox("Hangi kamera (renkli bölgeler)")
        self.pano_src.stateChanged.connect(lambda *_: self._update_pano())
        row.addWidget(self.pano_lidar)
        row.addWidget(self.pano_src)
        row.addStretch(1)
        row.addWidget(QtWidgets.QLabel("Orta = ileri, sol kenar = arka-sol, sağ kenar = arka-sağ; üst = gökyüzü"))
        lay.addLayout(row)
        self.pano_view = ImageView()
        lay.addWidget(self.pano_view, 1)
        return w

    def _update_pano(self):
        cams = self.cameras()
        W, H = 1440, 720
        pano, src, names = panorama.render(cams, self.ds.images, self.ds.T_base_lidar, W, H, pts_lidar=self.ds.points)
        if self.pano_src.isChecked():
            pal = np.array([[37, 125, 224], [244, 114, 48], [0, 184, 148], [242, 166, 0], [238, 127, 172],
                            [0, 138, 23], [106, 76, 226], [236, 70, 71]], np.uint8)
            tint = np.where((src >= 0)[..., None], pal[np.maximum(src, 0) % len(pal)], 0)
            pano = (0.55 * pano + 0.45 * tint).astype(np.uint8)
        if self.pano_lidar.isChecked():
            pts = self.ds.points @ self.ds.T_base_lidar[:3, :3].T + self.ds.T_base_lidar[:3, 3]
            d = pts - self.ds.T_base_lidar[:3, 3]
            r = np.linalg.norm(d, axis=1)
            az = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
            el = np.degrees(np.arcsin(np.clip(d[:, 2] / r, -1, 1)))
            uv = np.stack([(180 - az) / 360 * W, (90 - el) / 180 * H], 1)
            pano = overlay(pano, uv, range_colors(r), radius=0)
        self.pano_view.set_image(pano)

    # ---- cloud tab
    def _cloud_tab(self):
        w = QtWidgets.QWidget()
        lay = QtWidgets.QVBoxLayout(w)
        self.cloud_label = QtWidgets.QLabel("")
        lay.addWidget(self.cloud_label)
        self.cloud_view = ImageView()
        lay.addWidget(self.cloud_view, 1)
        return w

    def _update_cloud(self):
        pts = self.ds.points
        rgb, src, names, nvis = colorize.colorize(pts, self.cameras(), self.ds.images, masks=self.ds.masks)
        d = pts @ self.ds.T_base_lidar[:3, :3].T
        r = np.linalg.norm(d, axis=1)
        az = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
        el = np.degrees(np.arcsin(np.clip(d[:, 2] / r, -1, 1)))
        W, H = 1440, 720
        img = np.full((H, W, 3), 40, np.uint8)
        uv = np.stack([(180 - az) / 360 * W, (90 - el) / 180 * H], 1)
        col = np.where((src >= 0)[:, None], rgb, np.array([[200, 200, 200]], np.uint8))
        img = overlay(img, uv, col.astype(np.uint8), radius=1)
        self.cloud_view.set_image(img)
        self.cloud_label.setText(f"LiDAR noktası: {len(pts)} — renklenen: %{100 * (src >= 0).mean():.1f} "
                                 f"(gri = hiçbir kamera görmüyor; renk uydurulmaz). En az iki kameranın gördüğü: "
                                 f"%{100 * (nvis >= 2).mean():.1f}")

    def _tab_changed(self, i):
        if i == 1:
            self._update_pano()
        elif i == 2:
            self._update_cloud()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset")
    ap.add_argument("--screenshot", default=None)
    a = ap.parse_args()
    app = QtWidgets.QApplication(sys.argv[:1])
    tool = Tool(Dataset(a.dataset))
    tool.show()
    if a.screenshot:
        for i, name in enumerate(("pairing", "360", "cloud")):
            tool.tabs.setCurrentIndex(i)
            app.processEvents()
            tool.grab().save(f"{a.screenshot}_{name}.png")
        if len(sys.argv) > 1 and os.environ.get("HEMICOLOR_TEST_AUTO"):
            tool.tabs.setCurrentIndex(0)
            tool._auto()
            app.processEvents()
            tool.grab().save(f"{a.screenshot}_pairing_auto.png")
            tool._auto_rig()
            app.processEvents()
            tool.grab().save(f"{a.screenshot}_pairing_rig.png")
        return 0
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
