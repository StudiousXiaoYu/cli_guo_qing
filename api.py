from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import uvicorn
import os
import base64
import httpx
import json
import asyncio
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="National Day Avatar Generator")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Set up templates
templates = Jinja2Templates(directory="templates")

# 目前写死
DASHSCOPE_API_KEY = ""
# Also check for common variations
if not DASHSCOPE_API_KEY:
    DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_APIKEY")
if not DASHSCOPE_API_KEY:
    DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_KEY")

# Strip whitespace if key exists
if DASHSCOPE_API_KEY:
    DASHSCOPE_API_KEY = DASHSCOPE_API_KEY.strip()

logger.info(f"DashScope API Key from environment: {'Set' if DASHSCOPE_API_KEY else 'Not set'}")
if DASHSCOPE_API_KEY:
    logger.info(f"API Key length: {len(DASHSCOPE_API_KEY)}")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    logger.info("Serving root page")
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read(), status_code=200)

@app.get("/debug/env")
async def debug_env():
    import os
    env_vars = dict(os.environ)
    # Filter for DashScope related vars
    dashscope_vars = {k: v for k, v in env_vars.items() if 'dashscope' in k.lower() or 'api' in k.lower()}
    return {
        "all_env_vars": dict(list(dashscope_vars.items())[:10]),  # Limit output
        "dashscope_api_key_configured": bool(DASHSCOPE_API_KEY),
        "dashscope_api_key": DASHSCOPE_API_KEY[:5] + "..." if DASHSCOPE_API_KEY else None
    }

@app.get("/health")
async def health_check():
    logger.info("Health check requested")
    return {
        "status": "healthy",
        "dashscope_api_key_configured": bool(DASHSCOPE_API_KEY),
        "dashscope_api_key": DASHSCOPE_API_KEY[:5] + "..." if DASHSCOPE_API_KEY else None
    }

# Define valid National Day themes
NATIONAL_DAY_THEMES = [
    "红旗飘扬，背景是金色烟花",
    "天安门广场前的国庆庆典",
    "大红灯笼和金色麦穗装饰",
    "牡丹花和烟花背景",
    "长城和烟花",
    "熊猫和国庆元素"
]

# Store for active tasks (in production, you'd use a proper database)
active_tasks = {}

@app.post("/generate")
async def generate_avatar(
    image: UploadFile = File(...),
    prompt: str = Form("红旗飘扬，背景是金色烟花")
):
    logger.info(f"Received request to generate avatar: filename={image.filename}, prompt={prompt}")
    
    # Validate that the prompt is one of our predefined National Day themes
    if prompt not in NATIONAL_DAY_THEMES:
        logger.warning(f"Invalid prompt provided: {prompt}")
        # Use a default National Day theme
        prompt = "红旗飘扬，背景是金色烟花"
        logger.info(f"Using default prompt: {prompt}")
    
    # Check if API key is configured
    if not DASHSCOPE_API_KEY:
        logger.warning("DashScope API key not configured, returning placeholder")
        # Return placeholder for demo purposes
        return {
            "message": "Avatar generated successfully!",
            "original_filename": image.filename,
            "prompt": prompt,
            "generated_url": "/static/images/sample.jpg"
        }
    
    try:
        # Read the uploaded image
        logger.info("Reading uploaded image")
        image_content = await image.read()
        logger.info(f"Image size: {len(image_content)} bytes")
        
        # Convert image to base64
        logger.info("Converting image to base64")
        image_base64 = base64.b64encode(image_content).decode('utf-8')
        logger.info(f"Base64 image length: {len(image_base64)} characters")
        
        # Prepare the request to DashScope
        headers = {
            "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
            "Content-Type": "application/json",
            "X-DashScope-Async": "enable"
        }
        
        payload = {
            "model": "wan2.5-i2i-preview",
            "input": {
                "prompt": f"在人物图片上添加国庆元素: {prompt}。保持人物清晰，国庆元素作为装饰叠加在图片上。",
                "images": [f"data:image/{image.content_type.split('/')[1]};base64,{image_base64}"]
            },
            "parameters": {
                "size": "1280*1280",
                "n": 1,
                "strength": 0.7  # Keep more of the original image
            }
        }
        
        logger.info("Sending request to DashScope API")
        logger.info(f"Request payload: {json.dumps(payload, indent=2)}")
        
        # Make the initial request to start the task
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://dashscope.aliyuncs.com/api/v1/services/aigc/image2image/image-synthesis",
                headers=headers,
                json=payload
            )
            
            logger.info(f"DashScope API response status: {response.status_code}")
            logger.info(f"DashScope API response headers: {dict(response.headers)}")
            
            if response.status_code != 200:
                error_text = await response.text()
                logger.error(f"Failed to start image generation task: {error_text}")
                raise HTTPException(status_code=response.status_code, detail=f"Failed to start image generation task: {error_text}")
            
            task_result = response.json()
            logger.info(f"Task result: {json.dumps(task_result, indent=2)}")
            
            task_id = task_result.get("output", {}).get("task_id")
            
            if not task_id:
                logger.error("Failed to get task ID from response")
                raise HTTPException(status_code=500, detail="Failed to get task ID")
            
            logger.info(f"Task ID: {task_id}")
            
            # Return task ID immediately so frontend can poll for status
            return {
                "message": "Task started successfully",
                "task_id": task_id,
                "status": "PENDING"
            }
            
    except Exception as e:
        logger.error(f"Error during avatar generation: {str(e)}", exc_info=True)
        # Return error response
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/task/{task_id}")
async def get_task_status(task_id: str):
    logger.info(f"Checking status for task: {task_id}")
    
    if not DASHSCOPE_API_KEY:
        return {
            "status": "FAILED",
            "message": "DashScope API key not configured"
        }
    
    try:
        async with httpx.AsyncClient() as client:
            task_response = await client.get(
                f"https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}",
                headers={"Authorization": f"Bearer {DASHSCOPE_API_KEY}"}
            )
            
            logger.info(f"Task status response status: {task_response.status_code}")
            
            if task_response.status_code == 200:
                task_data = task_response.json()
                logger.info(f"Task data: {json.dumps(task_data, indent=2)}")
                
                task_status = task_data.get("output", {}).get("task_status")
                logger.info(f"Task status: {task_status}")
                
                if task_status == "SUCCEEDED":
                    result_url = task_data.get("output", {}).get("results", [{}])[0].get("url")
                    logger.info(f"Task succeeded, result URL: {result_url}")
                    return {
                        "status": "SUCCEEDED",
                        "result_url": result_url
                    }
                elif task_status == "FAILED":
                    error_message = task_data.get("output", {}).get("message", "Unknown error")
                    logger.error(f"Image generation failed: {error_message}")
                    return {
                        "status": "FAILED",
                        "message": error_message
                    }
                else:
                    # Still running
                    return {
                        "status": task_status,
                        "message": "Task is still processing"
                    }
            else:
                logger.error(f"Failed to get task status: {task_response.status_code}")
                return {
                    "status": "FAILED",
                    "message": f"Failed to get task status: {task_response.status_code}"
                }
                
    except Exception as e:
        logger.error(f"Error checking task status: {str(e)}", exc_info=True)
        return {
            "status": "FAILED",
            "message": str(e)
        }

if __name__ == "__main__":
    logger.info("Starting FastAPI application")
    uvicorn.run(app, host="127.0.0.1", port=8000)