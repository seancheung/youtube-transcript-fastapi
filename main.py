import os
from fastapi import FastAPI, HTTPException
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.proxies import WebshareProxyConfig, GenericProxyConfig
from youtube_transcript_api.formatters import (
    JSONFormatter,
    TextFormatter,
    WebVTTFormatter,
    SRTFormatter,
)
from pydantic import BaseModel
from typing import Optional

app = FastAPI(
    title="YouTube Transcript API",
    description="FastAPI service for retrieving YouTube video transcripts",
    version="1.0.0",
)


def create_api_instance():
    """
    Create YouTubeTranscriptApi instance with proxy configuration from environment variables.
    
    Supports two proxy configurations:
    1. Webshare Proxy (recommended for production):
       - WEBSHARE_PROXY_USERNAME
       - WEBSHARE_PROXY_PASSWORD
       - WEBSHARE_FILTER_IP_LOCATIONS (optional, comma-separated country codes)
    
    2. Generic HTTP/HTTPS Proxy:
       - HTTP_PROXY_URL
       - HTTPS_PROXY_URL
    
    If no proxy environment variables are set, creates instance without proxy.
    """
    # Check for Webshare proxy configuration
    webshare_username = os.getenv("WEBSHARE_PROXY_USERNAME")
    webshare_password = os.getenv("WEBSHARE_PROXY_PASSWORD")
    
    if webshare_username and webshare_password:
        filter_locations = os.getenv("WEBSHARE_FILTER_IP_LOCATIONS")
        proxy_config = WebshareProxyConfig(
            proxy_username=webshare_username,
            proxy_password=webshare_password,
            filter_ip_locations=filter_locations.split(",") if filter_locations else None,
        )
        print(f"Using Webshare proxy with username: {webshare_username}")
        if filter_locations:
            print(f"Filtering IP locations: {filter_locations}")
        return YouTubeTranscriptApi(proxy_config=proxy_config)
    
    # Check for generic proxy configuration
    http_proxy_url = os.getenv("HTTP_PROXY_URL")
    https_proxy_url = os.getenv("HTTPS_PROXY_URL")
    
    if http_proxy_url or https_proxy_url:
        proxy_config = GenericProxyConfig(
            http_url=http_proxy_url,
            https_url=https_proxy_url,
        )
        print(f"Using generic proxy - HTTP: {http_proxy_url}, HTTPS: {https_proxy_url}")
        return YouTubeTranscriptApi(proxy_config=proxy_config)
    
    # No proxy configuration
    print("No proxy configuration found, using direct connection")
    return YouTubeTranscriptApi()


ytt_api = create_api_instance()


class TranscriptRequest(BaseModel):
    video_id: str
    languages: Optional[list[str]] = None
    preserve_formatting: Optional[bool] = False


class TranscriptListRequest(BaseModel):
    video_id: str


class TranscriptFormatRequest(BaseModel):
    video_id: str
    languages: Optional[list[str]] = None
    preserve_formatting: Optional[bool] = False
    format: str = "json"  # json, text, webvtt, srt


class TranscriptTranslateRequest(BaseModel):
    video_id: str
    source_languages: Optional[list[str]] = None
    target_language: str
    preserve_formatting: Optional[bool] = False


@app.get("/")
def root():
    return {
        "message": "YouTube Transcript API Service",
        "endpoints": {
            "GET /health": "Health check",
            "POST /transcript": "Fetch transcript for a video",
            "POST /transcript/list": "List available transcripts for a video",
            "POST /transcript/format": "Fetch and format transcript",
            "POST /transcript/translate": "Fetch and translate transcript",
        },
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/transcript")
def get_transcript(request: TranscriptRequest):
    """
    Fetch transcript for a given video ID.
    
    Returns the raw transcript data as a list of dictionaries.
    """
    try:
        if request.languages:
            transcript = ytt_api.fetch(
                request.video_id,
                languages=request.languages,
                preserve_formatting=request.preserve_formatting,
            )
        else:
            transcript = ytt_api.fetch(
                request.video_id,
                preserve_formatting=request.preserve_formatting,
            )
        
        return {
            "video_id": transcript.video_id,
            "language": transcript.language,
            "language_code": transcript.language_code,
            "is_generated": transcript.is_generated,
            "transcript": transcript.to_raw_data(),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/transcript/list")
def list_transcripts(request: TranscriptListRequest):
    """
    List all available transcripts for a given video ID.
    
    Returns metadata about all available transcripts.
    """
    try:
        transcript_list = ytt_api.list(request.video_id)
        
        transcripts = []
        for transcript in transcript_list:
            transcripts.append({
                "video_id": transcript.video_id,
                "language": transcript.language,
                "language_code": transcript.language_code,
                "is_generated": transcript.is_generated,
                "is_translatable": transcript.is_translatable,
                "translation_languages": [
                    {"language": lang.language, "language_code": lang.language_code}
                    for lang in transcript.translation_languages
                ],
            })
        
        return {
            "video_id": request.video_id,
            "transcripts": transcripts,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/transcript/format")
def get_formatted_transcript(request: TranscriptFormatRequest):
    """
    Fetch and format transcript in the specified format.
    
    Supported formats: json, text, webvtt, srt
    """
    try:
        if request.languages:
            transcript = ytt_api.fetch(
                request.video_id,
                languages=request.languages,
                preserve_formatting=request.preserve_formatting,
            )
        else:
            transcript = ytt_api.fetch(
                request.video_id,
                preserve_formatting=request.preserve_formatting,
            )
        
        # Select formatter based on format type
        if request.format == "json":
            formatter = JSONFormatter()
        elif request.format == "text":
            formatter = TextFormatter()
        elif request.format == "webvtt":
            formatter = WebVTTFormatter()
        elif request.format == "srt":
            formatter = SRTFormatter()
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported format: {request.format}. Supported formats: json, text, webvtt, srt",
            )
        
        formatted_transcript = formatter.format_transcript(transcript)
        
        return {
            "video_id": transcript.video_id,
            "language": transcript.language,
            "language_code": transcript.language_code,
            "is_generated": transcript.is_generated,
            "format": request.format,
            "content": formatted_transcript,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/transcript/translate")
def translate_transcript(request: TranscriptTranslateRequest):
    """
    Fetch and translate transcript to the target language.
    
    Uses YouTube's automatic translation feature.
    """
    try:
        # Get the transcript list
        transcript_list = ytt_api.list(request.video_id)
        
        # Find the source transcript
        if request.source_languages:
            transcript = transcript_list.find_transcript(request.source_languages)
        else:
            # Find any available transcript
            transcript = transcript_list.find_transcript(['en'])
        
        # Translate the transcript
        translated_transcript_obj = transcript.translate(request.target_language)
        
        # Fetch the translated transcript
        translated_transcript = translated_transcript_obj.fetch(
            preserve_formatting=request.preserve_formatting
        )
        
        return {
            "video_id": translated_transcript.video_id,
            "language": translated_transcript.language,
            "language_code": translated_transcript.language_code,
            "is_generated": translated_transcript.is_generated,
            "transcript": translated_transcript.to_raw_data(),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
