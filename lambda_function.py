import json
import boto3
import os
from PIL import Image
import numpy as np
from skimage.metrics import structural_similarity as ssim
from io import BytesIO

s3_client = boto3.client('s3')
BUCKET_NAME = 'oriane-frames'

def download_frame(shortcode, frame_number, platform, extension):
    """Download a single frame from S3."""
    key = f"{platform}/{shortcode}/{frame_number}.{extension}"
    try:
        response = s3_client.get_object(Bucket=BUCKET_NAME, Key=key)
        return Image.open(BytesIO(response['Body'].read()))
    except s3_client.exceptions.NoSuchKey:
        return None

def get_all_frames(shortcode, platform, extension):
    """Get all available frames for a given shortcode."""
    frames = []
    frame_number = 0
    while True:
        frame = download_frame(shortcode, frame_number, platform, extension)
        if frame is None:
            break
        frames.append(frame)
        frame_number += 1
    return frames

def compare_frames(frame1, frame2):
    """Compare two frames using structural similarity index."""
    # Convert images to grayscale and resize to same size
    frame1 = frame1.convert('L')
    frame2 = frame2.convert('L')
    
    # Resize to same size if different
    if frame1.size != frame2.size:
        frame2 = frame2.resize(frame1.size)
    
    # Convert to numpy arrays
    arr1 = np.array(frame1)
    arr2 = np.array(frame2)
    
    # Calculate SSIM
    similarity = ssim(arr1, arr2)
    return similarity

def lambda_handler(event, context):
    try:
        # Extract parameters from the event
        monitored_shortcode = event.get('monitored_shortcode')
        watched_shortcodes = event.get('watched_shortcodes', [])
        platform = event.get('platform', 'instagram')
        extension = event.get('extension', 'png')
        
        if not monitored_shortcode or not watched_shortcodes:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'error': 'Missing required parameters: monitored_shortcode and watched_shortcodes'
                })
            }
        
        # Get frames for monitored shortcode
        monitored_frames = get_all_frames(monitored_shortcode, platform, extension)
        if not monitored_frames:
            return {
                'statusCode': 404,
                'body': json.dumps({
                    'error': f'No frames found for monitored shortcode: {monitored_shortcode}'
                })
            }
        
        results = []
        # Compare each watched shortcode against monitored shortcode
        for watched_shortcode in watched_shortcodes:
            watched_frames = get_all_frames(watched_shortcode, platform, extension)
            if not watched_frames:
                results.append({
                    'watched_shortcode': watched_shortcode,
                    'error': 'No frames found'
                })
                continue
            
            # Compare each frame
            frame_comparisons = []
            for i, (monitored_frame, watched_frame) in enumerate(zip(monitored_frames, watched_frames)):
                similarity = compare_frames(monitored_frame, watched_frame)
                frame_comparisons.append({
                    'frame_number': i,
                    'similarity': float(similarity)
                })
            
            results.append({
                'watched_shortcode': watched_shortcode,
                'frame_comparisons': frame_comparisons,
                'average_similarity': float(np.mean([comp['similarity'] for comp in frame_comparisons]))
            })
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'monitored_shortcode': monitored_shortcode,
                'results': results
            })
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e)
            })
        }
