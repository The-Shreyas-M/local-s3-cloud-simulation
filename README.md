# Pro Local Cloud Manager (Local S3)

![Poster](poster.jpg)

A simple **local cloud storage** demo: a Streamlit web UI that manages an S3-compatible bucket running on **LocalStack** (Docker). It auto-detects your PC’s LAN IP so you can open the UI from another device (e.g., your phone) on the same network.

## Features

- Create “folders” (S3 prefixes)
- Upload files (to root or a selected folder)
- List bucket contents
- Open/view files via the LocalStack object URL
- Delete files/folders

## Tech

- Python + Streamlit
- `boto3` S3 client
- LocalStack (S3) via Docker

## Prerequisites

- Docker Desktop
- Python 3.x
- AWS CLI (used only to create the bucket)

## Quick start

### 1) Start LocalStack (S3)

```bash
docker run --rm -it \
  -p 4566:4566 -p 4510-4559:4510-4559 \
  -e HOSTNAME_EXTERNAL=0.0.0.0 \
  localstack/localstack
```

### 2) Configure dummy AWS credentials

LocalStack accepts any credentials. If you haven’t configured AWS CLI before:

```bash
aws configure
```

Use `test` for the access key/secret, and pick any default region (e.g. `us-east-1`).

### 3) Create the bucket

```bash
aws --endpoint-url=http://localhost:4566 --region us-east-1 s3 mb s3://my-lab-bucket
```

### 4) Install dependencies

```bash
pip install streamlit boto3
```

### 5) Run the app

**Full UI**

```bash
streamlit run app.py --server.address 0.0.0.0
```

**Mobile-friendly UI (simpler)**

```bash
streamlit run appv1.py --server.address 0.0.0.0
```

Open it on your PC at:

- http://localhost:8501

If you’re on the same Wi‑Fi, open it on your phone using the IP shown in the app (for example):

- `http://<your-pc-ip>:8501`

## Notes / Troubleshooting

- The bucket name is hard-coded as `my-lab-bucket` in the app.
- The S3 endpoint is `http://<pc-ip>:4566` (LocalStack).
- If phone access doesn’t work, check Windows Firewall rules for inbound port **8501**.

## License

Add a license if you plan to publish this publicly.
