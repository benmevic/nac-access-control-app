# NAC Sistemi - Network Access Control

RADIUS protokolü kullanılarak geliştirilmiş AAA (Authentication, Authorization, Accounting) sistemi.

## Kullanılan Teknolojiler

- FreeRADIUS 3.2
- FastAPI (Python 3.13)
- PostgreSQL 16
- Redis 7
- Docker Compose

## Kurulum

### Gereksinimler

- Docker Desktop kurulu olmalıdır
- Git kurulu olmalıdır

### Adımlar

1. Repoyu klonla

git clone [<repo-url>](https://github.com/benmevic/nac-access-control-app)
cd nac-system

2. .env dosyasını oluştur

cp .env.example .env

.env dosyasını açıp şifreleri değiştir.

3. Sistemi başlat

docker-compose up -d

4. Servislerin ayakta olduğunu kontrol et

docker-compose ps

Tüm servisler healthy durumunda olmalıdır.

## Test

PAP Authentication testi:

docker exec nac_freeradius radtest admin1 "Admin@1234" localhost 0 testing123

MAB testi:

echo "User-Name=aa:bb:cc:dd:ee:ff,User-Password=aa:bb:cc:dd:ee:ff,Calling-Station-Id=aa:bb:cc:dd:ee:ff,Service-Type=10" | docker exec -i nac_freeradius radclient localhost:1812 auth testing123

Accounting testi:

echo "Acct-Session-Id=sess001,User-Name=employee1,Acct-Status-Type=Start,NAS-IP-Address=127.0.0.1" | docker exec -i nac_freeradius radclient localhost:1813 acct testing123

API testi:

curl http://localhost:8000/health
curl http://localhost:8000/users
curl http://localhost:8000/sessions/active

## API Endpointleri

- POST /auth - Kimlik doğrulama
- POST /authorize - Yetkilendirme ve VLAN atama
- POST /accounting - Oturum kaydı
- GET /users - Kullanıcı listesi
- POST /users - Yeni kullanıcı oluştur
- GET /sessions/active - Aktif oturumlar
- GET /health - Servis durumu

Swagger UI: http://localhost:8000/docs

## Test Kullanıcıları

| Kullanıcı  | Sifre      | Grup     | VLAN |
|------------|------------|----------|------|
| admin1     | Admin@1234 | admin    | 10   |
| employee1  | Emp@1234   | employee | 20   |
| guest1     | Guest@1234 | guest    | 30   |

## Environment Variables

Tum degiskenler icin .env.example dosyasina bakiniz.

## Servisler

| Servis     | Port      | Aciklama                  |
|------------|-----------|---------------------------|
| FreeRADIUS | 1812 UDP  | RADIUS Authentication     |
| FreeRADIUS | 1813 UDP  | RADIUS Accounting         |
| FastAPI    | 8000 TCP  | Policy Engine             |
| PostgreSQL | -         | Veritabani (ic ag)        |
| Redis      | -         | Cache ve Rate Limit (ic ag)|