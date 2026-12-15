-- Vardiya Takip Sistemi —
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS departmanlar (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    ad   TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS calisanlar (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    ad           TEXT NOT NULL,
    soyad        TEXT NOT NULL,
    telefon      TEXT,
    departman_id INTEGER NOT NULL REFERENCES departmanlar(id) ON DELETE RESTRICT
);
CREATE TABLE IF NOT EXISTS vardiya_tipleri (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    ad        TEXT NOT NULL UNIQUE,
    baslangic TEXT NOT NULL,
    bitis     TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS atamalar (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    calisan_id      INTEGER NOT NULL REFERENCES calisanlar(id) ON DELETE CASCADE,
    vardiya_tipi_id INTEGER NOT NULL REFERENCES vardiya_tipleri(id) ON DELETE RESTRICT,
    tarih           TEXT NOT NULL,           -- YYYY-MM-DD
    UNIQUE (calisan_id, tarih)               -- bir çalışan günde tek vardiya
);


INSERT INTO departmanlar (ad) VALUES ('Kasa'), ('Depo'), ('Güvenlik');
INSERT INTO vardiya_tipleri (ad, baslangic, bitis) VALUES
    ('Sabah', '08:00', '16:00'), ('Akşam', '16:00', '00:00'), ('Gece', '00:00', '08:00');
INSERT INTO calisanlar (ad, soyad, telefon, departman_id) VALUES
    ('Ayşe', 'Yılmaz', '05321234567', 1),
    ('Mehmet', 'Kaya', '05337654321', 2),
    ('Elif', 'Demir', '', 3);
INSERT INTO atamalar (calisan_id, vardiya_tipi_id, tarih) VALUES
    (1, 1, '2026-12-14'), (1, 1, '2026-12-15'), (2, 2, '2026-12-14');


SELECT c.*, d.ad AS departman_adi FROM calisanlar c
  JOIN departmanlar d ON d.id = c.departman_id ORDER BY c.ad, c.soyad;
SELECT * FROM atamalar WHERE tarih BETWEEN ? AND ?;
INSERT INTO atamalar (calisan_id, vardiya_tipi_id, tarih) VALUES (?,?,?)
  ON CONFLICT(calisan_id, tarih) DO UPDATE SET vardiya_tipi_id = excluded.vardiya_tipi_id;
DELETE FROM atamalar WHERE calisan_id = ? AND tarih = ?;
INSERT INTO departmanlar (ad) VALUES (?);
UPDATE departmanlar SET ad = ? WHERE id = ?;
DELETE FROM departmanlar WHERE id = ?;
INSERT INTO calisanlar (ad, soyad, telefon, departman_id) VALUES (?,?,?,?);
UPDATE calisanlar SET ad=?, soyad=?, telefon=?, departman_id=? WHERE id=?;
DELETE FROM calisanlar WHERE id = ?;
INSERT INTO vardiya_tipleri (ad, baslangic, bitis) VALUES (?,?,?);
UPDATE vardiya_tipleri SET ad=?, baslangic=?, bitis=? WHERE id=?;
DELETE FROM vardiya_tipleri WHERE id = ?;
