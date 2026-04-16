import streamlit as st
import boto3
import socket
import io
from botocore.exceptions import ClientError

# --- AUTO-DETECTOR ---
def get_pc_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 1))
        IP = s.getsockname()[0]
    except Exception: IP = '127.0.0.1'
    finally: s.close()
    return IP

PC_IP = get_pc_ip()
BUCKET_NAME = "my-lab-bucket"
ENDPOINT = f'http://{PC_IP}:4566'

s3 = boto3.client('s3', endpoint_url=ENDPOINT, aws_access_key_id='test', 
                  aws_secret_access_key='test', region_name='us-east-1')

st.set_page_config(page_title="Pro Cloud Manager", layout="wide")
st.title("☁️ Pro Local Cloud Manager")

# --- SIDEBAR: FOLDER CREATION ---
st.sidebar.header("📁 Create Folder")
new_folder = st.sidebar.text_input("Folder Name")
if st.sidebar.button("Create"):
    if new_folder:
        # In S3, a folder is just an empty object ending in '/'
        path = new_folder if new_folder.endswith('/') else f"{new_folder}/"
        s3.put_object(Bucket=BUCKET_NAME, Key=path)
        st.sidebar.success(f"Folder '{new_folder}' created!")
        st.rerun()

# --- MAIN: UPLOAD ---
st.header("📤 Upload File")
target_folder = st.selectbox("Select Destination Folder", 
                             ["Root"] + [obj['Key'] for obj in s3.list_objects_v2(Bucket=BUCKET_NAME).get('Contents', []) if obj['Key'].endswith('/')])

uploaded_file = st.file_uploader("Choose file")
if uploaded_file and st.button("Upload"):
    prefix = "" if target_folder == "Root" else target_folder
    full_path = f"{prefix}{uploaded_file.name}"
    s3.upload_fileobj(uploaded_file, BUCKET_NAME, full_path)
    st.success(f"Uploaded to {full_path}")

st.divider()

# --- MAIN: FILE EXPLORER ---
st.header("📂 Cloud File Explorer")

def list_all():
    return s3.list_objects_v2(Bucket=BUCKET_NAME).get('Contents', [])

items = list_all()
if not items:
    st.info("Cloud is empty.")
else:
    for obj in items:
        key = obj['Key']
        is_folder = key.endswith('/')
        
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            st.write(f"{'📁' if is_folder else '📄'} **{key}**")
        
        with col2:
            if not is_folder:
                # Generate a temporary URL to view/download the file
                # Since it's local, we just point directly to the LocalStack URL
                file_url = f"{ENDPOINT}/{BUCKET_NAME}/{key}"
                st.link_button("👁️ Open/View", file_url)
        
        with col3:
            if st.button("🗑️", key=f"del_{key}"):
                s3.delete_object(Bucket=BUCKET_NAME, Key=key)
                st.rerun()