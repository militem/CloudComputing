# lambda_function.py
import os, json, csv, io
import boto3

s3 = boto3.client("s3")
BUCKET = os.getenv("BUCKET_NAME", "inventory_bucket")

def _resp(code, body):
    return {
        "statusCode": code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps(body)
    }

def _normalize_row(row):
    # Hace las cabeceras insensibles a mayúsculas/minúsculas y normaliza claves
    lowered = { (k or "").strip().lower(): (v or "").strip() for k, v in row.items() }
    store = lowered.get("store") or lowered.get("tienda") or ""
    item = lowered.get("item") or lowered.get("articulo") or ""
    count = lowered.get("count") or lowered.get("cantidad") or "0"
    try:
        count = int(count)
    except:
        count = 0
    return {"store": store, "item": item, "count": count}

def _list_csv_keys(bucket):
    # Lista todos los archivos CSV del bucket
    keys = []
    continuation = None
    while True:
        kwargs = {"Bucket": bucket, "MaxKeys": 1000}
        if continuation:
            kwargs["ContinuationToken"] = continuation
        
        resp = s3.list_objects_v2(**kwargs)
        for obj in resp.get("Contents", []):
            key = obj["Key"]
            if key.lower().endswith(".csv"):
                keys.append(key)
        if resp.get("IsTruncated"):
            continuation = resp.get("NextContinuationToken")
        else:
            break
    return keys

def _read_csv_from_s3(bucket, key):
    obj = s3.get_object(Bucket=bucket, Key=key)
    body = obj["Body"].read()
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError:
        text = body.decode("latin-1")
    f = io.StringIO(text)
    reader = csv.DictReader(f)
    for row in reader:
        yield _normalize_row(row)

def lambda_handler(event, context):
    raw_path = event.get("rawPath", "/items")
    path_params = event.get("pathParameters") or {}
    store_filter = path_params.get("store")
    try:
        keys = _list_csv_keys(BUCKET)
        items = []
        for k in keys:
            for row in _read_csv_from_s3(BUCKET, k):
                items.append(row)
        if store_filter:
            sf = store_filter.strip().lower()
            items = [r for r in items if (r.get("store","").lower() == sf)]
            
        return _resp(200, items)
    except Exception as e:
        return _resp(500, {"error": str(e)})