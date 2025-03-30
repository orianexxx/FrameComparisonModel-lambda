import json
from lambda_function import lambda_handler

# Define the test event payload
event = {
    "job_id": "762e7ae1-a7ff-46cf-934e-c5f8f9c1b810",
    "monitored_shortcode": "DHq_qE-vWjW",
    "watched_shortcodes": [
        "DGDjKd3oCRc",
        "DGRAmj3s3o-",
        "DHRH0WGJU4J",
        "DGAtueNiuUe",
        "DG1KbHkqD5k",
        "DGRChv1Mzvz"
    ],
    "platform": "instagram",
    "extension": "jpg"
}

# Dummy context for local testing (can be None)
context = None

if __name__ == "__main__":
    response = lambda_handler(event, context)
    print(json.dumps(response, indent=2))
