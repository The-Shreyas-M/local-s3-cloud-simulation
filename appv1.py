import streamlit as st
import boto3
import socket
from botocore.exceptions import ClientError

# --- AUTO-DETECT PC IP ---
def get_pc_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Doesn't even have to be reachable, just used to find local interface
        s.connect(('8.8.8.8', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

PC_IP = get_pc_ip()
BUCKET_NAME = "my-lab-bucket"

# Connect using the PC's actual IP so your phone can "see" the S3 service
s3 = boto3.client(
    's3',
    endpoint_url=f'http://{PC_IP}:4566',
    aws_access_key_id='test',
    aws_secret_access_key='test',
    region_name='us-east-1'
)

st.set_page_config(page_title="Cloud Lab Mobile", page_icon="☁️")

st.title("☁️ Mobile Cloud Manager")
st.info(f"Access this on your phone at: http://{PC_IP}:8501")

# --- UPLOAD SECTION ---
st.header("📤 Upload")
uploaded_file = st.file_uploader("Select a file from your Phone/PC")

if uploaded_file is not None:
    if st.button("Push to Cloud"):
        with st.spinner('Uploading...'):
            s3.upload_fileobj(uploaded_file, BUCKET_NAME, uploaded_file.name)
            st.success(f"Uploaded {uploaded_file.name} successfully!")

st.divider()

# --- MANAGEMENT SECTION ---
st.header("📂 Cloud Explorer")

def refresh_files():
    try:
        response = s3.list_objects_v2(Bucket=BUCKET_NAME)
        return response.get('Contents', [])
    except Exception:
        return []

files = refresh_files()

if not files:
    st.write("Bucket is empty.")
else:
    for obj in files:
        name = obj['Key']
        col1, col2 = st.columns([4, 1])
        with col1:
            st.text(f"📄 {name}")
        with col2:
            if st.button("🗑️", key=name):
                s3.delete_object(Bucket=BUCKET_NAME, Key=name)
                st.rerun()