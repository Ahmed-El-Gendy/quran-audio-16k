# Quran recitations and adhkar, small files (16 kbps)

Two murattal recitations of the whole Quran, one recording per ayah, made small for phones with little space or
slow internet.

| Recitation | Source (64 kbps MP3) | Files here |
|---|---|---|
| Mahmoud Khalil Al-Husary | https://everyayah.com/data/Husary_64kbps/ | release `husary-16k-v1` |
| Abdul Basit Abdus-Samad (murattal) | https://everyayah.com/data/Abdul_Basit_Murattal_64kbps/ | release `abdul_basit-16k-v1` |

And the adhkar of Hisn al-Muslim, 259 recordings, published by [IslamHouse.com](https://islamhouse.com/ar/audios/263352/):

| Recordings | Source (MP3) | Files here |
|---|---|---|
| Hisn al-Muslim, read by Hamad al-Duraihim (حمد الدريهم) | [IslamHouse.com](https://islamhouse.com/ar/audios/263352/); the files were taken from https://www.hisnmuslim.com/audio/ar/ | release `adhkar-16k-v1` |

Only the file size was changed: HE-AAC, mono, 16 kbps, one `.m4a` per ayah or dhikr. Nothing was cut, joined or edited.

## How the files are packed
Each recitation has 114 files, one per surah (`001.pack` to `114.pack`). A pack is the surah's `.m4a` files one after
the other, in the order of the ayahs. `sizes.txt` gives the size of each ayah's file, so one ayah, a page or a whole surah
can be downloaded with one HTTP range request.

The adhkar are in one file, `adhkar.pack`, in the order of `sizes.txt`; the numbers are those of hisnmuslim.com.

## Rights
The recordings belong to their owners. They are shared here free of charge, for listening to the Quran and the adhkar, with no ads.
The adhkar recordings are used under the [usage policy of IslamHouse.com](https://github.com/IslamHouse-API/multilingual-quran-hadith-islamic-content-database-api-hub#-what-is-allowed): the source is named and the reading is not changed. IslamHouse did not make or review these small copies.
If you own the rights to one of them and want it removed, please open an issue and it will be removed.

`build.py`, `adhkar.py` and the workflows in this repository make the files.
