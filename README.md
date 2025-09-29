# 国庆头像生成器 National Day Avatar Generator

使用AI技术为您的头像添加国庆元素，庆祝祖国生日！

## 功能特点 Features

- 上传个人头像
- 添加国庆元素（红旗、烟花、天安门等）
- 实时预览生成效果
- 一键下载生成的头像

## 技术栈 Tech Stack

- 前端：HTML + CSS + JavaScript
- 后端：Python + FastAPI
- AI：阿里云 DashScope 图像生成API

## 安装与运行 Setup and Run

1. 克隆项目：
   ```
   git clone <repository-url>
   cd national-day-avatar-generator
   ```

2. 安装依赖：
   ```
   pip install -r requirements.txt
   ```

3. 配置 DashScope API Key（可选，但推荐）：
   ```
   export DASHSCOPE_API_KEY=your_api_key_here
   ```
   如果不配置API Key，应用会使用示例图片作为演示。

4. 运行应用：
   ```
   python api.py
   ```

5. 访问应用：
   打开浏览器访问 `http://localhost:8000`

## DashScope API 配置

要启用真实的图像生成功能，需要配置阿里云 DashScope API：

1. 注册阿里云账号并开通DashScope服务
2. 获取API Key
3. 设置环境变量：
   ```bash
   # Linux/Mac
   export DASHSCOPE_API_KEY=your_api_key_here
   
   # Windows CMD
   set DASHSCOPE_API_KEY=your_api_key_here
   
   # Windows PowerShell
   $env:DASHSCOPE_API_KEY="your_api_key_here"
   ```

## 项目结构 Project Structure

```
national-day-avatar-generator/
├── api.py                 # FastAPI 应用主文件
├── requirements.txt       # 项目依赖
├── templates/             # HTML 模板
│   └── index.html         # 主页面
├── static/                # 静态资源
│   ├── css/
│   │   └── style.css      # 样式文件
│   ├── js/
│   │   └── main.js        # JavaScript 逻辑
│   └── images/
│       └── sample.jpg     # 示例图片
└── README.md              # 说明文档
```

## 使用方法 Usage

1. 打开头像生成页面
2. 点击上传区域选择个人头像
3. 选择或输入想要添加的国庆元素
4. 点击"生成国庆头像"按钮
5. 预览生成结果并下载

## 注意事项 Notes

- 上传的图片大小不能超过5MB
- 支持JPG、PNG格式的图片
- 如果未配置API Key，将显示示例图片

## 许可证 License

本项目仅供学习交流使用。