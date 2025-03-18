# Instagram Frame Comparison Lambda Function

This Lambda function compares frames from different Instagram posts stored in S3. It downloads frames from the specified S3 bucket and compares them using structural similarity index (SSIM).

## Requirements

- Python 3.10
- AWS Lambda with appropriate IAM permissions to access S3
- Required Python packages (see requirements.txt)

## Input Parameters

The Lambda function expects the following JSON input:

```json
{
    "monitored_shortcode": "string",
    "watched_shortcodes": ["string"],
    "platform": "instagram",
    "extension": "png"
}
```

### Parameters Description:
- `monitored_shortcode`: The Instagram post shortcode to compare against
- `watched_shortcodes`: List of Instagram post shortcodes to compare with the monitored shortcode
- `platform`: Platform name (default: "instagram")
- `extension`: File extension (default: "png")

## Output

The function returns a JSON response with the following structure:

```json
{
    "statusCode": 200,
    "body": {
        "monitored_shortcode": "string",
        "results": [
            {
                "watched_shortcode": "string",
                "frame_comparisons": [
                    {
                        "frame_number": 0,
                        "similarity": 0.95
                    }
                ],
                "average_similarity": 0.95
            }
        ]
    }
}
```

## S3 Structure

The function expects the following S3 structure:
```
oriane-frames/
└── instagram/
    └── <shortcode>/
        ├── 0.png
        ├── 1.png
        └── ...
```

## Error Handling

The function handles various error cases:
- Missing required parameters (400)
- No frames found for monitored shortcode (404)
- General errors (500)

## Setup

1. Create a new Lambda function with Python 3.10 runtime
2. Upload the contents of this repository
3. Configure the Lambda function with appropriate memory (recommended: 512MB) and timeout (recommended: 30 seconds)
4. Ensure the Lambda function has IAM permissions to access the S3 bucket
