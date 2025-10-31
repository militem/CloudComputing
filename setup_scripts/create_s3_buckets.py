import os
import boto3
import uuid, time
import shelve
from dotenv import load_dotenv

load_dotenv()  

s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    aws_session_token=os.getenv("AWS_SESSION_TOKEN"),  # may be None if not set
    region_name=os.getenv("AWS_DEFAULT_REGION", "us-east-1"),
)

sufijo = "alex001"

base_names = [
    f"inventory-uploads-{sufijo}",
    f"inventory-web-{sufijo}",
]

suffix = f"{time.strftime('%Y%m%d')}-{uuid.uuid4().hex[:8]}"
buckets = [f"{base}-{suffix}" for base in base_names]
print(buckets)

# Create the buckets
for bucket in buckets:
    # NOTE: If you're NOT in us-east-1, you should pass CreateBucketConfiguration with the region.
    s3.create_bucket(Bucket=bucket)
    print(f"Bucket {bucket} creado.")

# Map them to your desired shelve keys
inventory_bucket, website_bucket = buckets[0], buckets[1]

# Persist to a local shelve file
with shelve.open("aws_resources.db") as db:
    db["inventory-bucket"] = inventory_bucket
    db["website-bucket"] = website_bucket 

print("Saved to shelve: images-bucket =", inventory_bucket, "; website-bucket =", website_bucket)