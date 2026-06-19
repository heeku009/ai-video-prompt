import streamlit as st
import requests
import time

# ตั้งค่าหน้าเว็บให้สวยงาม
st.set_page_config(page_title="AI Video Generator", layout="centered")

st.title("🎬 AI Image-to-Video Maker")
st.write("อัปโหลดรูปภาพพร้อมพิมพ์ข้อความเพื่อสั่งให้ AI เสกวิดีโอได้ตามใจชอบ")

# เรียกใช้งานรหัสลับ API Key จากระบบ Streamlit Secrets
api_key = st.secrets.get("STABILITY_API_KEY")

if not api_key:
    st.error("🔑 ไม่พบรหัส STABILITY_API_KEY กรุณาเข้าไปตั้งค่าใน Advanced settings (Secrets) ก่อนนะครับ")
else:
    # 1. กล่องอัปโหลดรูปภาพ
    uploaded_file = st.file_uploader("📸 1. เลือกรูปภาพของคุณ (รองรับ JPG, PNG)", type=["jpg", "jpeg", "png"])

    if uploaded_file is not None:
        st.image(uploaded_file, caption="รูปภาพต้นฉบับของคุณ", use_container_width=True)
        
        # 2. ช่องพิมพ์คำสั่งสั่งงาน (Prompt)
        text_prompt = st.text_input(
            "✍️ 2. พิมพ์คำสั่งควบคุมแนววิดีโอ (เป็นภาษาอังกฤษ)", 
            value="Slowly zoom in, cinematic lighting, ultra high quality"
        )
        
        # 3. แถบเลื่อนปรับความแรงของการขยับ
        motion_bucket_id = st.slider("🚀 3. ระดับความแรงของการเคลื่อนไหว (Motion)", min_value=1, max_value=255, value=127)
        
        # ปุ่มสั่งงานเจเนอเรท
        if st.button("✨ เริ่มเจเนอเรทวิดีโอออกมา", type="primary"):
            with st.spinner("🤖 AI กำลังอบวิดีโอให้คุณ... ระบบจะเช็คผลลัพธ์ทุก ๆ 10 วินาที กรุณารอสักครู่นะครับ"):
                try:
                    # นำไฟล์รูปและข้อความส่งไปที่เซิร์ฟเวอร์หลัก (ลิงก์แก้ไขถูกต้องล่าสุด 100%)
                    generation_url = "https://api.stability.ai/v2beta/image-to-video"
                    
                    headers = {"authorization": f"Bearer {api_key}"}
                    files = {"image": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    data = {
                        "prompt": text_prompt,
                        "cfg_scale": 1.8,
                        "motion_bucket_id": int(motion_bucket_id)
                    }
                    
                    response = requests.post(generation_url, headers=headers, files=files, data=data)
                    
                    if response.status_code == 200:
                        generation_id = response.json().get("id")
                        
                        # ลิงก์สำหรับไปรับไฟล์ผลลัพธ์วิดีโอ (แก้ไขถูกต้องล่าสุด 100%)
                        result_url = f"https://api.stability.ai/v2beta/image-to-video/result/{generation_id}"
                        
                        while True:
                            result_response = requests.get(result_url, headers=headers)
                            
                            if result_response.status_code == 202:
                                # วิดีโอยังอบไม่เสร็จ ให้รอ 10 วินาทีแล้วเช็คใหม่
                                time.sleep(10)
                            elif result_response.status_code == 200:
                                st.success("🎉 เสกวิดีโอเสร็จเรียบร้อยแล้วค๊าบ!")
                                video_bytes = result_response.content
                                
                                # แสดงผลวิดีโอบนหน้าจอเว็บ
                                st.video(video_bytes)
                                
                                # ปุ่มสำหรับกดดาวน์โหลดลงมือถือ
                                st.download_button(
                                    label="💾 ดาวน์โหลดวิดีโอ (MP4)",
                                    data=video_bytes,
                                    file_name="ai_video.mp4",
                                    mime="video/mp4"
                                )
                                break
                            else:
                                st.error(f"❌ เกิดข้อผิดพลาดระหว่างดึงวิดีโอ: {result_response.text}")
                                break
                    else:
                        st.error(f"❌ ส่งข้อมูลไปหา AI ไม่สำเร็จ: {response.text}")
                except Exception as e:
                    st.error(f"❌ ระบบขัดข้อง: {str(e)}")
