# filepath: published-content-report/published-content-report/src/utils/youtube_api_helper.py

import os
import google.auth
from googleapiclient.discovery import build
from typing import List, Dict, Any

# Configuration for YouTube API
API_SERVICE_NAME = 'youtube'
API_VERSION = 'v3'

def get_youtube_service():
    credentials, _ = google.auth.default()
    return build(API_SERVICE_NAME, API_VERSION, credentials=credentials)

def fetch_published_videos(channel_id: str) -> List[Dict[str, Any]]:
    youtube = get_youtube_service()
    request = youtube.search().list(
        part='snippet',
        channelId=channel_id,
        maxResults=50,
        order='date',
        type='video'
    )
    response = request.execute()
    return response.get('items', [])

def fetch_video_details(video_ids: List[str]) -> List[Dict[str, Any]]:
    youtube = get_youtube_service()
    request = youtube.videos().list(
        part='snippet,contentDetails,statistics',
        id=','.join(video_ids)
    )
    response = request.execute()
    return response.get('items', [])

def list_published_content(channel_id: str) -> Dict[str, Any]:
    videos = fetch_published_videos(channel_id)
    video_ids = [video['id']['videoId'] for video in videos if 'videoId' in video['id']]
    video_details = fetch_video_details(video_ids)

    published_content = {
        'videos': video_details,
        'count': len(video_details)
    }
    
    return published_content

def generate_report(channel_id: str) -> None:
    published_content = list_published_content(channel_id)
    print(f"Total Published Videos: {published_content['count']}")
    for video in published_content['videos']:
        print(f"Title: {video['snippet']['title']}, Published At: {video['snippet']['publishedAt']}, Views: {video['statistics']['viewCount']}")