// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const imageInput = document.getElementById('imageInput');
const previewSection = document.getElementById('previewSection');
const previewImage = document.getElementById('previewImage');
const changeImageBtn = document.getElementById('changeImageBtn');
const promptInput = document.getElementById('promptInput');
const generateBtn = document.getElementById('generateBtn');
const resultSection = document.getElementById('resultSection');
const resultImage = document.getElementById('resultImage');
const downloadBtn = document.getElementById('downloadBtn');
const regenerateBtn = document.getElementById('regenerateBtn');
const loadingSection = document.getElementById('loadingSection');
const loadingText = loadingSection.querySelector('p');

let uploadedImageFile = null;
let taskId = null;
let pollInterval = null;

// Event Listeners
uploadArea.addEventListener('click', () => {
    imageInput.click();
});

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.style.borderColor = '#DE2910';
    uploadArea.style.backgroundColor = 'rgba(222, 41, 16, 0.05)';
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.style.borderColor = 'rgba(222, 41, 16, 0.3)';
    uploadArea.style.backgroundColor = 'rgba(255, 255, 255, 0.7)';
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.style.borderColor = 'rgba(222, 41, 16, 0.3)';
    uploadArea.style.backgroundColor = 'rgba(255, 255, 255, 0.7)';
    
    if (e.dataTransfer.files.length) {
        handleImageUpload(e.dataTransfer.files[0]);
    }
});

imageInput.addEventListener('change', (e) => {
    if (e.target.files.length) {
        handleImageUpload(e.target.files[0]);
    }
});

changeImageBtn.addEventListener('click', () => {
    imageInput.click();
});

generateBtn.addEventListener('click', generateAvatar);

downloadBtn.addEventListener('click', downloadAvatar);

regenerateBtn.addEventListener('click', () => {
    resultSection.style.display = 'none';
    generateBtn.disabled = false;
});

// Functions
function handleImageUpload(file) {
    console.log('Handling image upload:', file.name);
    
    // Check if file is an image
    if (!file.type.match('image.*')) {
        alert('请选择图片文件！');
        return;
    }
    
    // Check file size (5MB limit)
    if (file.size > 5 * 1024 * 1024) {
        alert('图片大小不能超过5MB！');
        return;
    }
    
    uploadedImageFile = file;
    
    const reader = new FileReader();
    reader.onload = (e) => {
        previewImage.src = e.target.result;
        uploadArea.style.display = 'none';
        previewSection.style.display = 'block';
        generateBtn.disabled = false;
        console.log('Image preview loaded');
    };
    reader.readAsDataURL(file);
}

async function generateAvatar() {
    if (!uploadedImageFile) {
        alert('请先上传头像！');
        return;
    }
    
    console.log('Starting avatar generation');
    
    // Show loading state
    loadingSection.style.display = 'block';
    generateBtn.disabled = true;
    generateBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 开始生成...';
    loadingText.textContent = '正在提交生成任务...';
    
    try {
        // Create FormData for the request
        const formData = new FormData();
        formData.append('image', uploadedImageFile);
        formData.append('prompt', promptInput.value);
        
        console.log('Sending request to backend with prompt:', promptInput.value);
        
        // Send request to our backend
        const response = await fetch('/generate', {
            method: 'POST',
            body: formData
        });
        
        console.log('Received response from backend:', response.status);
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(`HTTP error! status: ${response.status}, message: ${errorData.detail || 'Unknown error'}`);
        }
        
        const result = await response.json();
        console.log('Generation task started:', result);
        
        if (result.task_id) {
            taskId = result.task_id;
            startPollingTaskStatus();
        } else {
            throw new Error('Failed to get task ID from response');
        }
    } catch (error) {
        console.error('Error generating avatar:', error);
        alert('生成失败，请重试！错误信息：' + error.message);
        // Reset UI
        loadingSection.style.display = 'none';
        generateBtn.disabled = false;
        generateBtn.innerHTML = '<i class="fas fa-magic"></i> 生成国庆头像';
    }
}

function startPollingTaskStatus() {
    console.log('Starting to poll task status for task:', taskId);
    
    // Clear any existing interval
    if (pollInterval) {
        clearInterval(pollInterval);
    }
    
    // Start polling every 3 seconds
    pollInterval = setInterval(async () => {
        try {
            const response = await fetch(`/task/${taskId}`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const statusData = await response.json();
            console.log('Task status:', statusData);
            
            switch (statusData.status) {
                case 'SUCCEEDED':
                    // Task completed successfully
                    clearInterval(pollInterval);
                    resultImage.src = statusData.result_url;
                    resultSection.style.display = 'block';
                    loadingSection.style.display = 'none';
                    generateBtn.innerHTML = '<i class="fas fa-magic"></i> 生成国庆头像';
                    generateBtn.disabled = false;
                    alert('国庆头像生成成功！');
                    // Scroll to result
                    resultSection.scrollIntoView({ behavior: 'smooth' });
                    break;
                    
                case 'FAILED':
                    // Task failed
                    clearInterval(pollInterval);
                    loadingSection.style.display = 'none';
                    generateBtn.disabled = false;
                    generateBtn.innerHTML = '<i class="fas fa-magic"></i> 生成国庆头像';
                    alert('生成失败：' + (statusData.message || 'Unknown error'));
                    break;
                    
                case 'PENDING':
                case 'RUNNING':
                    // Task is still processing
                    loadingText.textContent = '正在生成中，请耐心等待...';
                    generateBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 生成中...';
                    break;
                    
                default:
                    // Unknown status
                    loadingText.textContent = `任务状态: ${statusData.status}`;
            }
        } catch (error) {
            console.error('Error checking task status:', error);
            // Continue polling despite errors
        }
    }, 3000); // Poll every 3 seconds
    
    // Set a timeout to stop polling after 5 minutes
    setTimeout(() => {
        if (pollInterval) {
            clearInterval(pollInterval);
            loadingSection.style.display = 'none';
            generateBtn.disabled = false;
            generateBtn.innerHTML = '<i class="fas fa-magic"></i> 生成国庆头像';
            alert('生成超时，请重试！');
        }
    }, 5 * 60 * 1000); // 5 minutes timeout
}

function downloadAvatar() {
    console.log('Downloading avatar');
    
    // Create a temporary link for downloading
    const link = document.createElement('a');
    link.href = resultImage.src;
    link.download = '国庆头像_' + new Date().getTime() + '.jpg';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    console.log('Avatar download initiated');
}