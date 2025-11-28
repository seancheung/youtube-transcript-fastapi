# YouTube Transcript FastAPI

A FastAPI-based HTTP service for retrieving YouTube video transcripts using the `youtube-transcript-api` library.

## Requirements

- Python 3.10+
- uv (for dependency management)

## Running the Service

### Using uv

1. Install dependencies:

```bash
uv sync
```

2. Run the service:

```bash
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

The service will be available at `http://localhost:8000`.

### Proxy Configuration

The service supports proxy configuration via environment variables to work around YouTube IP bans. You can use either Webshare residential proxies (recommended) or generic HTTP/HTTPS proxies.

#### Webshare Proxy (Recommended)

Set the following environment variables:

```bash
export WEBSHARE_PROXY_USERNAME="your-proxy-username"
export WEBSHARE_PROXY_PASSWORD="your-proxy-password"
export WEBSHARE_FILTER_IP_LOCATIONS="us,de"  # Optional: comma-separated country codes
```

Then run the service:

```bash
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

#### Generic HTTP/HTTPS Proxy

Set the following environment variables:

```bash
export HTTP_PROXY_URL="http://user:pass@proxy.example.com:port"
export HTTPS_PROXY_URL="https://user:pass@proxy.example.com:port"
```

Then run the service:

```bash
uv run uvicorn main:app --host 0.0.0.0 --port 8000
```

### Using Docker

1. Build the Docker image:

```bash
docker build -t youtube-transcript-fastapi .
```

2. Run the container:

```bash
docker run -p 8000:8000 youtube-transcript-fastapi
```

3. Run with Webshare proxy:

```bash
docker run -p 8000:8000 \
  -e WEBSHARE_PROXY_USERNAME="your-proxy-username" \
  -e WEBSHARE_PROXY_PASSWORD="your-proxy-password" \
  -e WEBSHARE_FILTER_IP_LOCATIONS="us,de" \
  youtube-transcript-fastapi
```

4. Run with generic proxy:

```bash
docker run -p 8000:8000 \
  -e HTTP_PROXY_URL="http://user:pass@proxy.example.com:port" \
  -e HTTPS_PROXY_URL="https://user:pass@proxy.example.com:port" \
  youtube-transcript-fastapi
```

### Using pre-built Docker image from GitHub Container Registry

```bash
docker pull ghcr.io/seancheung/youtube-transcript-fastapi:main
docker run -p 8000:8000 ghcr.io/seancheung/youtube-transcript-fastapi:main
```

With proxy configuration:

```bash
docker run -p 8000:8000 \
  -e WEBSHARE_PROXY_USERNAME="your-proxy-username" \
  -e WEBSHARE_PROXY_PASSWORD="your-proxy-password" \
  ghcr.io/seancheung/youtube-transcript-fastapi:main
```

## Environment Variables

The service supports the following optional environment variables for proxy configuration:

### Webshare Proxy Configuration

| Variable | Description | Required | Example |
|----------|-------------|----------|---------|
| `WEBSHARE_PROXY_USERNAME` | Webshare proxy username | Yes (for Webshare) | `your-username` |
| `WEBSHARE_PROXY_PASSWORD` | Webshare proxy password | Yes (for Webshare) | `your-password` |
| `WEBSHARE_FILTER_IP_LOCATIONS` | Comma-separated country codes to filter proxy IPs | No | `us,de,uk` |

### Generic Proxy Configuration

| Variable | Description | Required | Example |
|----------|-------------|----------|---------|
| `HTTP_PROXY_URL` | HTTP proxy URL with credentials | Yes (for generic proxy) | `http://user:pass@proxy.com:8080` |
| `HTTPS_PROXY_URL` | HTTPS proxy URL with credentials | Yes (for generic proxy) | `https://user:pass@proxy.com:8080` |

**Note:** If no proxy environment variables are set, the service will use a direct connection to YouTube. Webshare proxy configuration takes priority over generic proxy configuration if both are set.

## API Documentation

Once the service is running, you can access the interactive API documentation at:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### GET /

Root endpoint that returns service information and available endpoints.

**Response:**

```json
{
  "message": "YouTube Transcript API Service",
  "endpoints": {
    "GET /health": "Health check",
    "POST /transcript": "Fetch transcript for a video",
    "POST /transcript/list": "List available transcripts for a video",
    "POST /transcript/format": "Fetch and format transcript",
    "POST /transcript/translate": "Fetch and translate transcript"
  }
}
```

### GET /health

Health check endpoint.

**Response:**

```json
{
  "status": "ok"
}
```

### POST /transcript

Fetch transcript for a given YouTube video.

**Request Body:**

```json
{
  "video_id": "dQw4w9WgXcQ",
  "languages": ["en"],
  "preserve_formatting": false
}
```

- `video_id` (required): YouTube video ID
- `languages` (optional): List of language codes in descending priority (defaults to English)
- `preserve_formatting` (optional): Whether to preserve HTML formatting (defaults to false)

**Response:**

```json
{
  "video_id": "dQw4w9WgXcQ",
  "language": "English",
  "language_code": "en",
  "is_generated": false,
  "transcript": [
    {
      "text": "Hey there",
      "start": 0.0,
      "duration": 1.54
    },
    {
      "text": "how are you",
      "start": 1.54,
      "duration": 4.16
    }
  ]
}
```

### POST /transcript/list

List all available transcripts for a given YouTube video.

**Request Body:**

```json
{
  "video_id": "dQw4w9WgXcQ"
}
```

**Response:**

```json
{
  "video_id": "dQw4w9WgXcQ",
  "transcripts": [
    {
      "video_id": "dQw4w9WgXcQ",
      "language": "English",
      "language_code": "en",
      "is_generated": false,
      "is_translatable": true,
      "translation_languages": [
        {
          "language": "German",
          "language_code": "de"
        },
        {
          "language": "Spanish",
          "language_code": "es"
        }
      ]
    }
  ]
}
```

### POST /transcript/format

Fetch and format transcript in a specific format.

**Request Body:**

```json
{
  "video_id": "dQw4w9WgXcQ",
  "languages": ["en"],
  "preserve_formatting": false,
  "format": "json"
}
```

- `video_id` (required): YouTube video ID
- `languages` (optional): List of language codes in descending priority
- `preserve_formatting` (optional): Whether to preserve HTML formatting
- `format` (optional): Output format - `json`, `text`, `webvtt`, or `srt` (defaults to `json`)

**Response (format: json):**

```json
{
  "video_id": "dQw4w9WgXcQ",
  "language": "English",
  "language_code": "en",
  "is_generated": false,
  "format": "json",
  "content": "[{\"text\": \"Hey there\", \"start\": 0.0, \"duration\": 1.54}, {\"text\": \"how are you\", \"start\": 1.54, \"duration\": 4.16}]"
}
```

**Response (format: text):**

```json
{
  "video_id": "dQw4w9WgXcQ",
  "language": "English",
  "language_code": "en",
  "is_generated": false,
  "format": "text",
  "content": "Hey there\nhow are you\n..."
}
```

**Response (format: srt):**

```json
{
  "video_id": "dQw4w9WgXcQ",
  "language": "English",
  "language_code": "en",
  "is_generated": false,
  "format": "srt",
  "content": "1\n00:00:00,000 --> 00:00:01,540\nHey there\n\n2\n00:00:01,540 --> 00:00:05,700\nhow are you\n\n..."
}
```

### POST /transcript/translate

Fetch and translate transcript to a target language using YouTube's automatic translation feature.

**Request Body:**

```json
{
  "video_id": "dQw4w9WgXcQ",
  "source_languages": ["en"],
  "target_language": "de",
  "preserve_formatting": false
}
```

- `video_id` (required): YouTube video ID
- `source_languages` (optional): List of source language codes to search for (defaults to English)
- `target_language` (required): Target language code to translate to
- `preserve_formatting` (optional): Whether to preserve HTML formatting (defaults to false)

**Response:**

```json
{
  "video_id": "dQw4w9WgXcQ",
  "language": "German",
  "language_code": "de",
  "is_generated": true,
  "transcript": [
    {
      "text": "Hallo",
      "start": 0.0,
      "duration": 1.54
    },
    {
      "text": "wie geht es dir",
      "start": 1.54,
      "duration": 4.16
    }
  ]
}
```

## Examples

### Using curl

Fetch a transcript:

```bash
curl -X POST "http://localhost:8000/transcript" \
  -H "Content-Type: application/json" \
  -d '{"video_id": "dQw4w9WgXcQ", "languages": ["en"]}'
```

List available transcripts:

```bash
curl -X POST "http://localhost:8000/transcript/list" \
  -H "Content-Type: application/json" \
  -d '{"video_id": "dQw4w9WgXcQ"}'
```

Get formatted transcript (SRT format):

```bash
curl -X POST "http://localhost:8000/transcript/format" \
  -H "Content-Type: application/json" \
  -d '{"video_id": "dQw4w9WgXcQ", "languages": ["en"], "format": "srt"}'
```

Translate transcript:

```bash
curl -X POST "http://localhost:8000/transcript/translate" \
  -H "Content-Type: application/json" \
  -d '{"video_id": "dQw4w9WgXcQ", "source_languages": ["en"], "target_language": "de"}'
```

### Using Python requests

```python
import requests

# Fetch transcript
response = requests.post(
    "http://localhost:8000/transcript",
    json={
        "video_id": "dQw4w9WgXcQ",
        "languages": ["en"]
    }
)
print(response.json())

# List available transcripts
response = requests.post(
    "http://localhost:8000/transcript/list",
    json={"video_id": "dQw4w9WgXcQ"}
)
print(response.json())

# Get formatted transcript
response = requests.post(
    "http://localhost:8000/transcript/format",
    json={
        "video_id": "dQw4w9WgXcQ",
        "languages": ["en"],
        "format": "srt"
    }
)
print(response.json())

# Translate transcript
response = requests.post(
    "http://localhost:8000/transcript/translate",
    json={
        "video_id": "dQw4w9WgXcQ",
        "source_languages": ["en"],
        "target_language": "de"
    }
)
print(response.json())
```

## Error Handling

The API returns appropriate HTTP status codes and error messages:

- `400 Bad Request`: Invalid video ID, unavailable transcript, or other API errors
- `422 Unprocessable Entity`: Invalid request body format

Error response example:

```json
{
  "detail": "Could not retrieve a transcript for the video dQw4w9WgXcQ! This is most likely caused by: No transcripts were found for any of the requested language codes: ['en']"
}
```

## License

MIT

## Related

- [youtube-transcript-api GitHub](https://github.com/jdepoix/youtube-transcript-api)