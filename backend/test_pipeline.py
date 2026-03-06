#!/usr/bin/env python3
import requests
import os

def test_pipeline():
    # Test the full pipeline with test_manuscript.docx
    test_file = "test_manuscript.docx"

    if not os.path.exists(test_file):
        print(f"❌ Test file {test_file} not found")
        return

    print("🚀 Testing full pipeline with fixes...")

    # Upload and format
    with open(test_file, "rb") as f:
        files = {"file": (test_file, f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
        data = {"style_guide": "apa7"}

        try:
            response = requests.post("http://localhost:8000/format", files=files, data=data, timeout=120)
            result = response.json()

            print(f"✅ Formatting completed!")
            print(f"📊 Compliance Score: {result['compliance_score']}%")
            print(f"📝 Changes made: {len(result['changes'])}")
            print(f"⚠️  Issues found: {len(result['issues'])}")

            # Check for title detection
            title_found = any(change['original'].lower().strip() in ['test manuscript title', 'manuscript title'] for change in result['changes'])
            if title_found:
                print("✅ Title detection working")
            else:
                print("❌ Title detection may need checking")

            # Download the file
            file_id = result['file_id']
            download_url = f"http://localhost:8000/download/{file_id}"

            download_response = requests.get(download_url)
            if download_response.status_code == 200:
                with open("test_output.docx", "wb") as out:
                    out.write(download_response.content)
                print("✅ Formatted document downloaded as test_output.docx")
                print("📄 Open test_output.docx in Word to verify formatting")
            else:
                print("❌ Failed to download formatted document")

        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_pipeline()