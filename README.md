# local-mac

A lightweight, self-hosted MAC address generator for home lab use. Generates locally-administered unicast MAC addresses that are safe to use on your network without conflicting with real hardware manufacturers.

## Features

- **Web UI** — Generate MAC addresses from your browser with one click
- **Copy to clipboard** — Instant copy button for generated addresses
- **Notes** — Tag each MAC address with a name or description (e.g., "Proxmox VM 1")
- **History** — Paginated history page showing all previously generated addresses
- **Duplicate prevention** — Never generates the same MAC address twice
- **REST API** — Generate addresses programmatically
- **Offline** — Never accesses the internet
- **No authentication required**

## Quick Start

```bash
git clone https://github.com/ericvitale/local-mac.git
cd local-mac
docker compose up -d --build
```

Open **http://localhost:5002** in your browser.

## Configuration

All configuration is optional and done through environment variables in `docker-compose.yml` or a `.env` file.

| Variable | Default | Description |
|---|---|---|
| `FIRST_OCTET` | *(random)* | Fixed first octet for all generated MACs (e.g., `A2`, `F6`). If not set, randomly picks from locally-administered values. |
| `OCTET_SEPARATOR` | `:` | Character(s) between octets. Common alternatives: `-` or `.` |

### Example `.env` file

```env
FIRST_OCTET=A2
OCTET_SEPARATOR=-
```

This would generate addresses like `A2-3F-B7-12-C8-9D`.

## API

### Generate a MAC address

**GET** `/api/generate`

```bash
curl http://localhost:5002/api/generate
```

```json
{"mac": "A2:5C:B8:3F:12:7D", "note": ""}
```

**GET** with note: `/api/generate?note=my+vm`

```bash
curl "http://localhost:5002/api/generate?note=my+vm"
```

```json
{"mac": "62:8A:C4:19:D3:F5", "note": "my vm"}
```

**POST** `/api/generate`

```bash
curl -X POST http://localhost:5002/api/generate \
  -H "Content-Type: application/json" \
  -d '{"note": "Proxmox VM 1"}'
```

```json
{"mac": "E6:7B:2D:A1:48:C0", "note": "Proxmox VM 1"}
```

### Delete a MAC address

**POST** `/api/delete`

```bash
curl -X POST http://localhost:5002/api/delete \
  -H "Content-Type: application/json" \
  -d '{"mac": "E6:7B:2D:A1:48:C0"}'
```

```json
{"deleted": "E6:7B:2D:A1:48:C0"}
```

### Update a note

**POST** `/api/save-note`

```bash
curl -X POST http://localhost:5002/api/save-note \
  -H "Content-Type: application/json" \
  -d '{"mac": "A2:5C:B8:3F:12:7D", "note": "TrueNAS VM"}'
```

```json
{"mac": "A2:5C:B8:3F:12:7D", "note": "TrueNAS VM"}
```

## How It Works

Generated MAC addresses use the **locally-administered** bit pattern, meaning the second hex digit of the first octet is always `2`, `6`, `A`, or `E`. This ensures they won't conflict with any manufacturer-assigned (globally unique) MAC addresses on your network.

All generated addresses are saved to `data/history.json` (mounted as a Docker volume) to prevent duplicates across restarts.

## Data Persistence

The `./data` directory is volume-mounted into the container. Your generated MAC history survives container rebuilds and restarts. To start fresh, simply delete `data/history.json`.

## Changing the Port

Edit the port mapping in `docker-compose.yml`:

```yaml
ports:
  - "8080:5002"   # access on port 8080
```

## Tech Stack

- Python / Flask
- Gunicorn
- Docker

## License

MIT
