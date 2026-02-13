from fastapi import FastAPI, UploadFile, File, HTTPException
import shutil
import os
import uuid

# Import your refactored functions
from repo.pre_processing import preprocess_image_logic
from repo.work import process_plot_layout
from repo.filter import filter_json_logic

app = FastAPI()
@app.get("/")
def h():
    return "Hello!!!"


@app.post("/extract-plots/")
async def extract_plots(file: UploadFile = File(...)):
    session_id = str(uuid.uuid4())
    upload_dir = f"temp_{session_id}"
    os.makedirs(upload_dir, exist_ok=True)
    
    try:
        # Save input
        input_path = os.path.join(upload_dir, "input.jpeg")
        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 1. Pre-process -> produces 'layout_bw.png'
        bw_path = os.path.join(upload_dir, "layout_bw.png")
        preprocess_image_logic(input_path, bw_path)

        # 2. Work -> produces 'plots_temp.json'
        temp_json = os.path.join(upload_dir, "plots_temp.json")
        annotated_img = os.path.join(upload_dir, "annotated.jpg")
        process_plot_layout(bw_path, temp_json, annotated_img)

        # 3. Filter -> Returns final dict
        final_data = filter_json_logic(temp_json)

        return final_data

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        shutil.rmtree(upload_dir)



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)