# BroadLink Manager — Custom Component dla Home Assistant

Integracja do zarządzania komendami IR/RF BroadLink bezpośrednio z poziomu Home Assistant.

## Funkcje

- 📋 Listowanie wszystkich pilotów BroadLink, urządzeń i komend jako encje HA
- 📡 **Uczenie nowych komend** IR/RF bezpośrednio z karty Lovelace
- ✏️ Zmiana nazw komend i urządzeń
- 🗑️ Usuwanie komend i całych urządzeń
- 🔄 Automatyczna aktualizacja rejestru encji po każdej zmianie
- 🃏 Dedykowana karta Lovelace z pełnym panelem zarządzania
- 🔌 Serwisy HA do użycia w automatyzacjach

---

## Instalacja

### 1. Skopiuj pliki integracji

```
/config/
├── .storage/                          ← tutaj HA przechowuje komendy BroadLink
├── custom_components/
│   └── broadlink_manager/
│       ├── __init__.py
│       ├── button.py
│       ├── config_flow.py
│       ├── const.py
│       ├── manifest.json
│       ├── store.py
│       ├── strings.json
│       ├── www/
│       │   └── broadlink-manager-card.js
│       └── brand/
│           ├── icon.png
│           └── logo.png
```

### 2. Dodaj integrację

**Ustawienia → Urządzenia i usługi → Dodaj integrację → BroadLink Manager**

Podaj ścieżkę do katalogu `.storage` (domyślnie `/config/.storage`).

### 3. Dodaj zasób Lovelace (tylko raz)

Po skonfigurowaniu integracji przejdź do **Ustawienia → Pulpity nawigacyjne → ⋮ → Zasoby → Dodaj zasób**:

```
URL:  /broadlink_manager/broadlink-manager-card.js
Typ:  Moduł JavaScript
```

Integracja serwuje plik JS bezpośrednio z własnego katalogu przez Home Assistant. Po jednorazowym dodaniu zasobu aktualizacje integracji automatycznie dostarczają nową wersję karty — nie trzeba kopiować pliku ani zmieniać URL.

### 4. Dodaj kartę do dashboardu

Edytuj dashboard → Dodaj kartę → ręcznie przez YAML:

```yaml
type: custom:broadlink-manager-card
```

---

## Karta Lovelace

Karta oferuje responsywny panel z półprzezroczystymi powierzchniami, stonowanymi gradientami i układem dostosowanym do ekranów dotykowych. Przyjazne nazwy pilotów są pobierane z encji `remote.*` (np. "BroadLink Remote 1"), a adres MAC pozostaje widoczny jako podtytuł.

Pole wyszukiwania filtruje piloty, urządzenia i komendy. Lista może być dodatkowo ograniczona do pilotów z komendami albo bez urządzeń. Podczas wyszukiwania pasujące sekcje rozwijają się automatycznie.

### Dostępne akcje

- **＋ urządzenie** — dodaj nowe urządzenie do pilota (z uczeniem pierwszej komendy)
- **＋** przy urządzeniu — dodaj nową komendę do istniejącego urządzenia
- **＋ nowa komenda** — kafelek na końcu listy komend (po rozwinięciu urządzenia)
- Kliknięcie w nazwę urządzenia lub komendy — zmiana nazwy
- 🗑 — usunięcie urządzenia lub komendy (z potwierdzeniem)

### Uczenie nowych komend

1. Kliknij **＋ urządzenie** lub **＋** przy urządzeniu
2. Wybierz pilota BroadLink z listy (`remote.*`)
3. Wpisz nazwę urządzenia (przy nowym) i nazwę komendy
4. Karta sprawdzi wymagane pola, dozwolone znaki i czy nazwa już istnieje
5. Kliknij **📡 UCZĘ** i naciśnij przycisk na fizycznym pilocie
6. Karta pokaże status uczenia; po sukcesie odświeży listę i wyczyści pole komendy, aby można było od razu uczyć następną

Po pojawieniu się nowych danych integracja odświeża encje `button` bez zmiany ich istniejących identyfikatorów. Nie trzeba ponownie mapować encji ani zmieniać konfiguracji karty.

### Aktualizacja karty

Plik JS jest częścią integracji. Po aktualizacji integracji Home Assistant serwuje nową wersję pod tym samym URL. Jeśli przeglądarka nadal pokazuje starą wersję, wykonaj twarde odświeżenie (Ctrl+Shift+R).

---

## Encje HA

Każda nauczona komenda staje się encją `button` w HA, pogrupowaną w urządzenia:

```
BroadLink Remote 1                    ← przyjazna nazwa pilota
└── Telewizor                         ← urządzenie podrzędne
    ├── button.power
    ├── button.volume_up
    └── button.mute
└── Klimatyzacja
    └── button.on_cool_22
```

Naciśnięcie przycisku wysyła komendę przez serwis `remote.send_command`.

Po zmianie nazwy urządzenia lub komendy rejestr HA jest aktualizowany zgodnie z nową nazwą. Zwykła aktualizacja integracji nie zmienia `unique_id` ani identyfikatorów istniejących urządzeń.

---

## Dostępne serwisy HA

### `broadlink_manager.list_devices`
Zwraca listę wszystkich pilotów, urządzeń i komend. Obsługuje `return_response`.

### `broadlink_manager.delete_command`
```yaml
service: broadlink_manager.delete_command
data:
  mac: "AA:BB:CC:DD:EE:FF"
  device: "Telewizor"
  command: "power"
```

### `broadlink_manager.rename_command`
```yaml
service: broadlink_manager.rename_command
data:
  mac: "AA:BB:CC:DD:EE:FF"
  device: "Telewizor"
  command: "vol_up"
  new_name: "volume_up"
```

### `broadlink_manager.rename_device`
```yaml
service: broadlink_manager.rename_device
data:
  mac: "AA:BB:CC:DD:EE:FF"
  device: "TV"
  new_name: "Telewizor"
```

### `broadlink_manager.delete_device`
```yaml
service: broadlink_manager.delete_device
data:
  mac: "AA:BB:CC:DD:EE:FF"
  device: "Stary pilot"
```

---

## Zdarzenia HA (Events)

| Zdarzenie | Dane |
|-----------|------|
| `broadlink_manager_devices_listed` | `{devices: [...]}` |
| `broadlink_manager_command_deleted` | `{mac, device, command}` |
| `broadlink_manager_command_renamed` | `{mac, device, old_name, new_name}` |
| `broadlink_manager_device_renamed` | `{mac, old_name, new_name}` |
| `broadlink_manager_device_deleted` | `{mac, device}` |

---

## Format plików

Integracja odczytuje pliki z `/config/.storage/` o wzorcu `broadlink_remote_*_codes`:

```json
{
  "version": 1,
  "minor_version": 1,
  "key": "broadlink_remote_e87072dec244_codes",
  "data": {
    "Telewizor": {
      "power": "JgBYAAAB...",
      "volume_up": "JgBYAAAB..."
    },
    "Klimatyzacja": {
      "on_cool_22": "JgBYAAAB..."
    }
  }
}
```

Pliki `*_flags` są pomijane — integracja czyta wyłącznie pliki `*_codes`.

---

## Znane ograniczenia

- Zasób karty trzeba dodać do Lovelace jeden raz; aktualizacje samej integracji dostarczają później aktualny plik JS
- Nazwy urządzeń i komend mogą zawierać tylko litery, cyfry, spacje, myślniki i podkreślenia
- Po zmianie nazwy urządzenia integracja wykonuje automatyczny reload — przez chwilę encje mogą być niedostępne

## Testy deweloperskie

Testy lokalne można uruchomić bez Home Assistant:

```sh
python -m unittest discover -s tests -v
node --check custom_components/broadlink_manager/www/broadlink-manager-card.js
node --test tests/card.test.js
```
