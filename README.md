# Quran recitations and adhkar, small files (16 kbps)

Two murattal recitations of the whole Quran, one recording per ayah, made small for phones with little space or
slow internet.

| Recitation | Source (64 kbps MP3) | Files here |
|---|---|---|
| Mahmoud Khalil Al-Husary | https://everyayah.com/data/Husary_64kbps/ | release `husary-16k-v1` |
| Abdul Basit Abdus-Samad (murattal) | https://everyayah.com/data/Abdul_Basit_Murattal_64kbps/ | release `abdul_basit-16k-v1` |

And the adhkar of Hisn al-Muslim, 272 recordings, published by [IslamHouse.com](https://islamhouse.com/ar/audios/263352/):

| Recordings | Source (MP3) | Files here |
|---|---|---|
| Hisn al-Muslim, read by Hamad al-Duraihim (حمد الدريهم) | [IslamHouse.com](https://islamhouse.com/ar/audios/263352/); the files were taken from https://www.hisnmuslim.com/audio/ar/ | releases `adhkar-16k-v1` and `adhkar-16k-v2` (259 recordings) |
| Morning and evening adhkar, read by Mishary Alafasy (مشاري راشد العفاسي), edition 1432 | IslamHouse.com: [morning](https://islamhouse.com/ar/audios/92368/), [evening](https://islamhouse.com/ar/audios/327603/) | release `adhkar-16k-v2` (10 recordings: 1293, 1296, 1297, 1305, 1306 and 1003, 1006, 1007, 1015, 1016) |
| Hisn al-Muslim, read by Sulaiman al-Shuwaihi (سليمان الشويهي) | [IslamHouse.com](https://islamhouse.com/ar/audios/2799103/) | release `adhkar-16k-v2` (3 recordings: 1033, 1050, 1233) |

The files were made smaller: HE-AAC, mono, 16 kbps, one `.m4a` per ayah or dhikr. The Quran files and the 259 recordings
of Hamad al-Duraihim are complete: nothing was cut, joined or edited.

The 13 recordings with numbers over 1000 are parts of longer recordings: each begins and ends in the pause before and after the
dhikr. In five of them (1003, 1006, 1007, 1015, 1016) the morning form is followed, after 0.7 seconds of silence, by the evening form
read by the same reader. No word inside a dhikr was removed, added or moved. The exact times are in `more.txt`.

## How the files are packed
Each recitation has 114 files, one per surah (`001.pack` to `114.pack`). A pack is the surah's `.m4a` files one after
the other, in the order of the ayahs. `sizes.txt` gives the size of each ayah's file, so one ayah, a page or a whole surah
can be downloaded with one HTTP range request.

The adhkar are in one file, `adhkar.pack`, in the order of `sizes.txt`. Numbers up to 267 are those of hisnmuslim.com; `adhkar-16k-v2` is
`adhkar-16k-v1` with the 13 recordings added at the end.

## Rights
The recordings belong to their owners. They are shared here free of charge, for listening to the Quran and the adhkar, with no ads.
The adhkar recordings are used under the [usage policy of IslamHouse.com](https://github.com/IslamHouse-API/multilingual-quran-hadith-islamic-content-database-api-hub#-what-is-allowed): the source and the reader are named and the words are not changed. IslamHouse did not make or review these copies.
If you own the rights to one of them and want it removed, please open an issue and it will be removed.

`build.py`, `adhkar.py`, `more.py` and the workflows in this repository make the files.
