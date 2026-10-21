# dataset_v0.1 — Licenses and Attribution

## Annotations

Bounding boxes, crowd flags and segmentation polygons are derived from the COCO 2017 `instances_*2017.json` annotations. COCO annotations are published by the COCO Consortium under the [Creative Commons Attribution 4.0 License](https://creativecommons.org/licenses/by/4.0/); see the COCO terms of use at <https://cocodataset.org/#termsofuse>. The İKA changes are: class subset/remapping to `classes.yaml`, license filtering and split selection. Attribution: *Lin et al., "Microsoft COCO: Common Objects in Context", ECCV 2014.*

## Images

The COCO Consortium does not own the image copyrights. Each image keeps the Flickr license recorded per row in `provenance.csv` (`license_id`, `license_name`, `flickr_url`). Image files are **not** stored or redistributed in this repository; only identifiers and source URLs are committed.

Allowed COCO license IDs for dataset_v0.1 (`build_config.yaml`):

| ID | License | Included | Note |
| --- | --- | --- | --- |
| 1 | Attribution-NonCommercial-ShareAlike | yes | Academic, non-commercial project use |
| 2 | Attribution-NonCommercial | yes | Academic, non-commercial project use |
| 3 | Attribution-NonCommercial-NoDerivs | **no** | Excluded to avoid derivative-work restrictions |
| 4 | Attribution | yes | |
| 5 | Attribution-ShareAlike | yes | |
| 6 | Attribution-NoDerivs | **no** | Excluded to avoid derivative-work restrictions |
| 7 | No known copyright restrictions | yes | |
| 8 | United States Government Work | yes | No image of this type was selected |

## Consequences

- The project is an academic Senior Design project, not a commercial product. NonCommercial images must not be used in any commercial deliverable; a commercial use would require rebuilding the dataset with license IDs 4, 5, 7 and 8 only.
- Papers/reports that show dataset images must credit the image's Flickr author/license through `flickr_url`.
- No personal data was collected by the team. COCO images may contain people; they are used only as published public research data and are not redistributed.
- This is a records/compliance summary written by the team, not legal advice.
