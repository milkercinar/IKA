# Vehicle Control

## Amaç

Navigation katmanından gelen hareket isteklerini paletli platformun motor sürücülerine uygun komutlara çevirmek.

## Girdiler

- Velocity command.
- Navigation output.
- Safety state.
- E-stop state.

## Çıktılar

- Motor sürücü komutları.
- Encoder feedback.
- Vehicle status.

## Açık Kararlar

- Motor sürücü kontrol protokolü: TBD.
- Encoder veri arayüzü: TBD.
- MCU gerekip gerekmediği: TBD.
- Motor komut limitleri: TBD.

Güvenlik limitleri gerçek saha testinden önce tanımlanmalıdır.

