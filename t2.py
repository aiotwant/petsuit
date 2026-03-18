import http.server
import socketserver
import qrcode
from io import BytesIO
import socket
import threading
import webbrowser
import os
import base64
import json
import requests
from urllib.parse import parse_qs, urlparse
import cgi

# API配置
API_KEY = "0d5cc395-6b41-4900-af01-05e02bdcdfef"
API_URL = "https://ark.cn-beijing.volces.com/api/v3"
MODEL = "doubao-seedream-5-0-260128"

# 创建上传和输出目录
UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# HTML内容 - 美化后的界面
HTML_CONTENT = '''<!DOCTYPE html>
<html>
<head>
    <title>🐕 DoggyStyle - AI狗狗服装设计</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(145deg, #4158D0 0%, #C850C0 46%, #FFCC70 100%);
            min-height: 100vh;
            padding: 24px;
            position: relative;
            overflow-x: hidden;
        }

        /* 装饰性背景元素 */
        body::before {
            content: '';
            position: absolute;
            top: -50%;
            right: -10%;
            width: 80%;
            height: 80%;
            background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0) 70%);
            border-radius: 50%;
            z-index: 0;
        }

        body::after {
            content: '🐕';
            position: absolute;
            bottom: 20px;
            left: 20px;
            font-size: 120px;
            opacity: 0.03;
            transform: rotate(-15deg);
            pointer-events: none;
        }

        .container {
            max-width: 1280px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border-radius: 48px;
            padding: 40px;
            box-shadow: 0 30px 60px rgba(0,0,0,0.25), 0 0 0 1px rgba(255,255,255,0.5) inset;
            position: relative;
            z-index: 1;
            border: 1px solid rgba(255,255,255,0.7);
        }

        /* 头部区域 */
        .header {
            text-align: center;
            margin-bottom: 40px;
            position: relative;
        }

        .header h1 {
            font-size: 3.5em;
            font-weight: 800;
            background: linear-gradient(135deg, #4158D0, #C850C0, #FFCC70);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 12px;
            letter-spacing: -1px;
            text-shadow: 0 10px 20px rgba(0,0,0,0.1);
        }

        .header .subtitle {
            font-size: 1.2em;
            color: #666;
            background: rgba(255,255,255,0.5);
            padding: 12px 24px;
            border-radius: 60px;
            display: inline-block;
            backdrop-filter: blur(10px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        }

        .header .subtitle span {
            background: linear-gradient(135deg, #C850C0, #FFCC70);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 700;
        }

        /* 主要内容区域 */
        .main-content {
            display: grid;
            grid-template-columns: 1.2fr 0.8fr;
            gap: 30px;
            margin-bottom: 30px;
        }

        /* 上传区域 */
        .upload-area {
            background: linear-gradient(145deg, #f8faff, #f0f3fd);
            border-radius: 32px;
            padding: 32px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.08), 0 0 0 1px rgba(255,255,255,0.8) inset;
        }

        .upload-title {
            font-size: 1.5em;
            font-weight: 700;
            color: #333;
            margin-bottom: 24px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .upload-title::before {
            content: '📸';
            font-size: 1.2em;
        }

        .file-input-wrapper {
            position: relative;
            border: 3px dashed rgba(65, 88, 208, 0.3);
            border-radius: 24px;
            padding: 40px 20px;
            text-align: center;
            background: white;
            cursor: pointer;
            transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.05);
        }

        .file-input-wrapper:hover {
            border-color: #4158D0;
            transform: translateY(-4px);
            box-shadow: 0 20px 40px rgba(65, 88, 208, 0.15);
            background: linear-gradient(145deg, white, #f8fbff);
        }

        .upload-icon {
            font-size: 56px;
            margin-bottom: 16px;
            display: block;
            filter: drop-shadow(0 10px 10px rgba(0,0,0,0.1));
        }

        .upload-text {
            font-size: 1.2em;
            font-weight: 600;
            color: #4158D0;
            margin-bottom: 8px;
        }

        .upload-hint {
            color: #888;
            font-size: 0.9em;
        }

        .file-input-wrapper input {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            opacity: 0;
            cursor: pointer;
        }

        .file-name {
            margin-top: 16px;
            padding: 8px 16px;
            background: rgba(65, 88, 208, 0.1);
            border-radius: 40px;
            color: #4158D0;
            font-size: 0.9em;
            font-weight: 500;
            display: inline-block;
        }

        .preview-container {
            margin-top: 20px;
            text-align: center;
            border-radius: 20px;
            overflow: hidden;
            background: linear-gradient(145deg, #f0f0f0, #ffffff);
            padding: 10px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        }

        .preview-image {
            max-width: 100%;
            max-height: 200px;
            border-radius: 16px;
            display: none;
            box-shadow: 0 10px 20px rgba(0,0,0,0.1);
        }

        /* 提示区域 */
        .prompt-area {
            background: white;
            border-radius: 32px;
            padding: 32px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.08);
        }

        .prompt-title {
            font-size: 1.5em;
            font-weight: 700;
            color: #333;
            margin-bottom: 24px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .prompt-title::before {
            content: '💭';
            font-size: 1.2em;
        }

        .prompt-input {
            width: 100%;
            padding: 20px;
            border: 2px solid #eef2f6;
            border-radius: 20px;
            font-size: 1em;
            font-family: 'Inter', sans-serif;
            resize: vertical;
            min-height: 140px;
            transition: all 0.3s;
            background: #f8fafd;
            margin-bottom: 24px;
        }

        .prompt-input:focus {
            outline: none;
            border-color: #C850C0;
            background: white;
            box-shadow: 0 10px 30px rgba(200, 80, 192, 0.1);
        }

        .suggestions {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-bottom: 24px;
        }

        .suggestion-tag {
            padding: 8px 16px;
            background: #f0f3fd;
            border-radius: 40px;
            font-size: 0.9em;
            color: #4158D0;
            cursor: pointer;
            transition: all 0.2s;
            border: 1px solid rgba(65, 88, 208, 0.2);
        }

        .suggestion-tag:hover {
            background: #4158D0;
            color: white;
            transform: scale(1.05);
            border-color: #4158D0;
        }

        .generate-btn {
            background: linear-gradient(145deg, #4158D0, #C850C0);
            color: white;
            border: none;
            padding: 18px 30px;
            border-radius: 60px;
            font-size: 1.2em;
            font-weight: 700;
            cursor: pointer;
            width: 100%;
            transition: all 0.3s;
            box-shadow: 0 10px 25px rgba(200, 80, 192, 0.3);
            letter-spacing: 0.5px;
        }

        .generate-btn:hover:not(:disabled) {
            transform: translateY(-3px);
            box-shadow: 0 20px 35px rgba(200, 80, 192, 0.4);
        }

        .generate-btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            filter: grayscale(0.5);
        }

        /* 加载动画 */
        .loading {
            text-align: center;
            padding: 60px 40px;
            background: linear-gradient(145deg, #f8faff, white);
            border-radius: 32px;
            margin: 30px 0;
            display: none;
            box-shadow: 0 20px 40px rgba(0,0,0,0.05);
        }

        .spinner {
            width: 70px;
            height: 70px;
            margin: 0 auto 30px;
            border: 4px solid rgba(65, 88, 208, 0.1);
            border-top: 4px solid #4158D0;
            border-right: 4px solid #C850C0;
            border-bottom: 4px solid #FFCC70;
            border-radius: 50%;
            animation: spin 1.2s cubic-bezier(0.68, -0.55, 0.265, 1.55) infinite;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .loading-text {
            font-size: 1.3em;
            font-weight: 600;
            background: linear-gradient(135deg, #4158D0, #C850C0);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
        }

        .loading-hint {
            color: #888;
            font-size: 0.95em;
        }

        /* 结果区域 */
        .results-section {
            margin-top: 40px;
            display: none;
        }

        .results-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 30px;
        }

        .results-title {
            font-size: 2em;
            font-weight: 800;
            background: linear-gradient(135deg, #4158D0, #C850C0);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .image-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 25px;
            margin-bottom: 30px;
        }

        .image-card {
            background: white;
            border-radius: 24px;
            padding: 15px;
            box-shadow: 0 15px 35px rgba(0,0,0,0.1);
            cursor: pointer;
            transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            position: relative;
            border: 3px solid transparent;
        }

        .image-card:hover {
            transform: translateY(-10px) scale(1.02);
            box-shadow: 0 30px 45px rgba(65, 88, 208, 0.2);
        }

        .image-card.selected {
            border-color: #C850C0;
            box-shadow: 0 20px 40px rgba(200, 80, 192, 0.3);
        }

        .image-card img {
            width: 100%;
            height: 220px;
            object-fit: cover;
            border-radius: 16px;
            transition: all 0.3s;
        }

        .image-card:hover img {
            transform: scale(1.02);
        }

        .checkmark {
            position: absolute;
            top: 20px;
            right: 20px;
            background: linear-gradient(135deg, #28a745, #20c997);
            color: white;
            width: 35px;
            height: 35px;
            border-radius: 50%;
            display: none;
            align-items: center;
            justify-content: center;
            font-size: 20px;
            font-weight: bold;
            box-shadow: 0 5px 15px rgba(40, 167, 69, 0.4);
            animation: popIn 0.3s cubic-bezier(0.68, -0.55, 0.265, 1.55);
        }

        @keyframes popIn {
            0% { transform: scale(0); }
            100% { transform: scale(1); }
        }

        .image-card.selected .checkmark {
            display: flex;
        }

        .card-label {
            margin-top: 12px;
            text-align: center;
            font-weight: 600;
            color: #333;
            font-size: 0.95em;
        }

        .submit-btn {
            background: linear-gradient(145deg, #28a745, #20c997);
            color: white;
            border: none;
            padding: 18px 40px;
            border-radius: 60px;
            font-size: 1.2em;
            font-weight: 700;
            cursor: pointer;
            width: 100%;
            max-width: 300px;
            margin: 0 auto;
            display: block;
            transition: all 0.3s;
            box-shadow: 0 10px 30px rgba(32, 201, 151, 0.3);
        }

        .submit-btn:hover {
            transform: translateY(-3px);
            box-shadow: 0 20px 40px rgba(32, 201, 151, 0.4);
        }

        /* 二维码区域 */
        .qr-section {
            margin-top: 40px;
            padding: 30px;
            background: linear-gradient(145deg, #f8faff, white);
            border-radius: 32px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 30px;
            border: 1px solid rgba(255,255,255,0.8);
        }

        .qr-info {
            flex: 1;
            min-width: 200px;
        }

        .qr-info h3 {
            font-size: 1.5em;
            font-weight: 700;
            color: #333;
            margin-bottom: 10px;
        }

        .qr-info p {
            color: #666;
            line-height: 1.6;
        }

        .qr-code {
            width: 150px;
            height: 150px;
            background: white;
            border-radius: 20px;
            padding: 10px;
            box-shadow: 0 15px 30px rgba(0,0,0,0.1);
        }

        .qr-code img {
            width: 100%;
            height: 100%;
            object-fit: contain;
        }

        .url-box {
            flex: 1;
            min-width: 250px;
            background: white;
            padding: 15px 20px;
            border-radius: 60px;
            border: 1px solid #eef2f6;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .url-box .url {
            flex: 1;
            color: #4158D0;
            font-weight: 500;
            word-break: break-all;
        }

        .copy-btn {
            background: #4158D0;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 40px;
            font-size: 0.9em;
            cursor: pointer;
            transition: all 0.2s;
        }

        .copy-btn:hover {
            background: #C850C0;
            transform: scale(1.05);
        }

        /* 模态框 - 美化版 */
        .modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.5);
            backdrop-filter: blur(8px);
            z-index: 2000;
            justify-content: center;
            align-items: center;
            animation: fadeIn 0.3s;
        }

        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }

        .modal-content {
            background: linear-gradient(145deg, white, #f8faff);
            padding: 40px;
            border-radius: 48px;
            max-width: 450px;
            width: 90%;
            text-align: center;
            animation: slideUp 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            box-shadow: 0 40px 80px rgba(0,0,0,0.3);
            border: 1px solid rgba(255,255,255,0.5);
        }

        @keyframes slideUp {
            from {
                transform: translateY(50px);
                opacity: 0;
            }
            to {
                transform: translateY(0);
                opacity: 1;
            }
        }

        .modal h2 {
            font-size: 2em;
            font-weight: 800;
            background: linear-gradient(135deg, #4158D0, #C850C0);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 20px;
        }

        .payment-qr {
            width: 280px;
            height: 280px;
            margin: 20px auto;
            border-radius: 24px;
            overflow: hidden;
            box-shadow: 0 20px 40px rgba(0,0,0,0.2);
            border: 4px solid white;
        }

        .payment-qr img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }

        .payment-amount {
            font-size: 2.5em;
            font-weight: 800;
            background: linear-gradient(135deg, #28a745, #20c997);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 15px 0 5px;
        }

        .payment-note {
            color: #666;
            font-size: 0.95em;
            margin-bottom: 25px;
            padding: 10px;
            background: rgba(0,0,0,0.02);
            border-radius: 40px;
        }

        .payment-button {
            background: linear-gradient(145deg, #28a745, #20c997);
            color: white;
            border: none;
            padding: 16px;
            border-radius: 60px;
            font-size: 1.1em;
            font-weight: 700;
            cursor: pointer;
            width: 100%;
            margin: 10px 0;
            transition: all 0.3s;
            box-shadow: 0 10px 25px rgba(32, 201, 151, 0.3);
        }

        .payment-button:hover:not(:disabled) {
            transform: translateY(-3px);
            box-shadow: 0 20px 35px rgba(32, 201, 151, 0.4);
        }

        .close-button {
            background: #f0f0f0;
            color: #666;
            border: none;
            padding: 16px;
            border-radius: 60px;
            font-size: 1.1em;
            font-weight: 600;
            cursor: pointer;
            width: 100%;
            transition: all 0.3s;
        }

        .close-button:hover {
            background: #e0e0e0;
            color: #333;
        }

        .payment-status {
            margin-top: 20px;
            padding: 15px;
            background: #d4edda;
            color: #155724;
            border-radius: 40px;
            display: none;
            font-weight: 500;
            animation: fadeIn 0.3s;
        }

        /* 消息提示 */
        .message {
            position: fixed;
            top: 30px;
            right: 30px;
            padding: 16px 30px;
            border-radius: 60px;
            color: white;
            font-weight: 600;
            z-index: 3000;
            animation: slideInRight 0.3s cubic-bezier(0.68, -0.55, 0.265, 1.55);
            box-shadow: 0 20px 40px rgba(0,0,0,0.2);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.3);
        }

        @keyframes slideInRight {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }

        .message.success {
            background: linear-gradient(145deg, rgba(40, 167, 69, 0.95), rgba(32, 201, 151, 0.95));
        }

        .message.error {
            background: linear-gradient(145deg, rgba(220, 53, 69, 0.95), rgba(200, 35, 51, 0.95));
        }

        /* 响应式设计 */
        @media (max-width: 768px) {
            .container {
                padding: 20px;
            }

            .main-content {
                grid-template-columns: 1fr;
            }

            .header h1 {
                font-size: 2.5em;
            }

            .qr-section {
                flex-direction: column;
                text-align: center;
            }

            .modal-content {
                padding: 30px;
            }

            .payment-qr {
                width: 220px;
                height: 220px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- 头部区域 -->
        <div class="header">
            <h1>🐕 DoggyStyle</h1>
            <div class="subtitle">
                <span>AI 宠物服装设计师</span> · 为爱宠定制专属时尚
            </div>
        </div>

        <!-- 主要内容区域 -->
        <div class="main-content">
            <!-- 上传区域 -->
            <div class="upload-area">
                <div class="upload-title">上传爱宠照片</div>
                <div class="file-input-wrapper" id="fileWrapper">
                    <span class="upload-icon">📸</span>
                    <div class="upload-text">点击或拖拽上传</div>
                    <div class="upload-hint">支持 JPG、PNG 格式</div>
                    <input type="file" id="imageInput" accept="image/*" required>
                    <div class="file-name" id="fileName"></div>
                </div>
                <div class="preview-container">
                    <img id="preview" class="preview-image" alt="预览">
                </div>
            </div>

            <!-- 提示区域 -->
            <div class="prompt-area">
                <div class="prompt-title">设计需求</div>
                <textarea id="prompt" class="prompt-input" placeholder="例如：为我的狗狗设计一件圣诞风格的毛衣，红色为主，带有雪花图案..."></textarea>

                <div class="suggestions">
                    <span class="suggestion-tag" onclick="setPrompt('圣诞毛衣，红色雪花图案')">🎄 圣诞毛衣</span>
                    <span class="suggestion-tag" onclick="setPrompt('休闲卫衣，蓝色，带帽子')">👕 休闲卫衣</span>
                    <span class="suggestion-tag" onclick="setPrompt('绅士西装，黑色，领结')">🎩 绅士西装</span>
                    <span class="suggestion-tag" onclick="setPrompt('可爱连衣裙，粉色，蝴蝶结')">👗 可爱裙装</span>
                    <span class="suggestion-tag" onclick="setPrompt('运动套装，荧光绿')">⚡ 运动风</span>
                </div>

                <button class="generate-btn" id="generateBtn" onclick="generateDesigns()">
                    ✨ 开始设计
                </button>
            </div>
        </div>

        <!-- 加载动画 -->
        <div class="loading" id="loading">
            <div class="spinner"></div>
            <div class="loading-text">AI 正在创作中...</div>
            <div class="loading-hint">为您的爱宠设计 5 款独特服装，预计需要 30 秒</div>
        </div>

        <!-- 结果区域 -->
        <div class="results-section" id="results">
            <div class="results-header">
                <h2 class="results-title">✨ 为您设计的 5 款服装</h2>
            </div>
            <div class="image-grid" id="imageGrid"></div>
            <button class="submit-btn" id="submitBtn" onclick="showPaymentModal()">
                ✅ 提交选中的设计
            </button>
        </div>

        <!-- 二维码区域 -->
        <div class="qr-section">
            <div class="qr-info">
                <h3>📱 手机同步访问</h3>
                <p>使用手机扫码，随时随地查看设计</p>
            </div>
            <div class="qr-code">
                <img src="/qr.png" alt="二维码">
            </div>
            <div class="url-box">
                <span class="url" id="serverUrl">{{SERVER_URL}}</span>
                <button class="copy-btn" onclick="copyUrl()">复制</button>
            </div>
        </div>
    </div>

    <!-- 支付模态框 -->
    <div class="modal" id="paymentModal">
        <div class="modal-content">
            <h2>💳 支付设计费</h2>
            <div class="payment-qr">
                <img src="/payment-qr" alt="收款二维码">
            </div>
            <div class="payment-amount">¥9.90</div>
            <div class="payment-note">微信 / 支付宝 扫码支付</div>
            <button class="payment-button" onclick="checkPayment()">✅ 我已支付</button>
            <button class="close-button" onclick="closePaymentModal()">✖️ 取消</button>
            <div class="payment-status" id="paymentStatus">
                支付成功！正在提交设计...
            </div>
        </div>
    </div>

    <script>
        let selectedImage = null;
        let generatedImages = [];

        // 设置提示文本
        function setPrompt(text) {
            document.getElementById('prompt').value = text;
        }

        // 复制URL
        function copyUrl() {
            const url = document.getElementById('serverUrl').textContent;
            navigator.clipboard.writeText(url).then(() => {
                showMessage('地址已复制到剪贴板', 'success');
            });
        }

        // 文件上传预览
        document.getElementById('imageInput').addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                document.getElementById('fileName').textContent = '已选择: ' + file.name;

                const reader = new FileReader();
                reader.onload = function(e) {
                    const preview = document.getElementById('preview');
                    preview.src = e.target.result;
                    preview.style.display = 'block';
                };
                reader.readAsDataURL(file);
            }
        });

        // 拖拽上传
        const fileWrapper = document.getElementById('fileWrapper');
        fileWrapper.addEventListener('dragover', (e) => {
            e.preventDefault();
            fileWrapper.style.background = 'linear-gradient(145deg, #f0f3ff, #e8eeff)';
            fileWrapper.style.borderColor = '#4158D0';
        });

        fileWrapper.addEventListener('dragleave', (e) => {
            e.preventDefault();
            fileWrapper.style.background = 'white';
            fileWrapper.style.borderColor = 'rgba(65, 88, 208, 0.3)';
        });

        fileWrapper.addEventListener('drop', (e) => {
            e.preventDefault();
            fileWrapper.style.background = 'white';
            fileWrapper.style.borderColor = 'rgba(65, 88, 208, 0.3)';

            const file = e.dataTransfer.files[0];
            if (file && file.type.startsWith('image/')) {
                document.getElementById('imageInput').files = e.dataTransfer.files;
                document.getElementById('fileName').textContent = '已选择: ' + file.name;

                const reader = new FileReader();
                reader.onload = function(e) {
                    const preview = document.getElementById('preview');
                    preview.src = e.target.result;
                    preview.style.display = 'block';
                };
                reader.readAsDataURL(file);
            }
        });

        // 生成设计
        function generateDesigns() {
            const prompt = document.getElementById('prompt').value;
            const imageFile = document.getElementById('imageInput').files[0];

            if (!prompt) {
                showMessage('请输入设计需求', 'error');
                return;
            }

            if (!imageFile) {
                showMessage('请上传狗狗照片', 'error');
                return;
            }

            // 显示加载动画
            document.getElementById('loading').style.display = 'block';
            document.getElementById('results').style.display = 'none';
            document.getElementById('generateBtn').disabled = true;

            // 创建FormData
            const formData = new FormData();
            formData.append('prompt', prompt);
            formData.append('image', imageFile);

            // 发送请求
            fetch('/generate', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                document.getElementById('loading').style.display = 'none';
                document.getElementById('generateBtn').disabled = false;

                if (data.success) {
                    displayResults(data.images);
                } else {
                    showMessage('生成失败：' + data.error, 'error');
                }
            })
            .catch(error => {
                document.getElementById('loading').style.display = 'none';
                document.getElementById('generateBtn').disabled = false;
                showMessage('请求失败：' + error, 'error');
            });
        }

        // 显示结果
        function displayResults(images) {
            generatedImages = images;
            const grid = document.getElementById('imageGrid');
            grid.innerHTML = '';

            images.forEach((img, index) => {
                const card = document.createElement('div');
                card.className = 'image-card';
                card.onclick = () => selectImage(index);

                card.innerHTML = `
                    <img src="${img}" alt="设计${index + 1}">
                    <div class="checkmark">✓</div>
                    <div class="card-label">设计款式 ${index + 1}</div>
                `;

                grid.appendChild(card);
            });

            document.getElementById('results').style.display = 'block';

            // 滚动到结果区域
            document.getElementById('results').scrollIntoView({ behavior: 'smooth', block: 'start' });
        }

        // 选择图片
        function selectImage(index) {
            const cards = document.querySelectorAll('.image-card');
            cards.forEach(card => card.classList.remove('selected'));
            cards[index].classList.add('selected');
            selectedImage = generatedImages[index];

            // 添加选中动画
            cards[index].style.animation = 'pulse 0.5s';
            setTimeout(() => {
                cards[index].style.animation = '';
            }, 500);
        }

        // 显示支付模态框
        function showPaymentModal() {
            if (!selectedImage) {
                showMessage('请先选择一款设计', 'error');
                return;
            }

            const modal = document.getElementById('paymentModal');
            modal.style.display = 'flex';
        }

        // 关闭支付模态框
        function closePaymentModal() {
            const modal = document.getElementById('paymentModal');
            modal.style.display = 'none';

            // 重置支付状态
            const paymentStatus = document.getElementById('paymentStatus');
            paymentStatus.style.display = 'none';
            paymentStatus.className = 'payment-status';

            // 启用支付按钮
            const paymentButton = document.querySelector('.payment-button');
            if (paymentButton) paymentButton.disabled = false;
        }

        // 检查支付（模拟支付成功）
        function checkPayment() {
            // 显示支付中状态
            const paymentStatus = document.getElementById('paymentStatus');
            paymentStatus.textContent = '支付成功！正在提交您的设计...';
            paymentStatus.style.display = 'block';
            paymentStatus.className = 'payment-status';

            // 禁用支付按钮
            const paymentButton = document.querySelector('.payment-button');
            paymentButton.disabled = true;

            // 模拟支付成功，2秒后提交
            setTimeout(() => {
                // 关闭模态框
                closePaymentModal();

                // 提交选中的设计
                submitSelection();

                // 启用支付按钮（为下次使用准备）
                paymentButton.disabled = false;
            }, 2000);
        }

        // 提交选中的设计
        function submitSelection() {
            showMessage('✨ 支付成功！设计已提交，感谢您的使用', 'success');
            console.log('选中的图片:', selectedImage);

            // 可以在这里添加保存选中设计的逻辑
        }

        // 显示提示消息
        function showMessage(text, type) {
            const message = document.createElement('div');
            message.className = `message ${type}`;
            message.textContent = text;
            document.body.appendChild(message);

            setTimeout(() => {
                message.remove();
            }, 3000);
        }

        // 添加脉冲动画样式
        const style = document.createElement('style');
        style.textContent = `
            @keyframes pulse {
                0% { transform: scale(1); }
                50% { transform: scale(1.05); }
                100% { transform: scale(1); }
            }
        `;
        document.head.appendChild(style);
    </script>
</body>
</html>'''


def get_local_ip():
    """获取本机IP"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"


def image_to_base64(image_path):
    """将本地图片转换为base64编码"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')


def download_image(url, save_path):
    """下载图片到本地"""
    response = requests.get(url)
    if response.status_code == 200:
        with open(save_path, 'wb') as f:
            f.write(response.content)
        return True
    return False


def generate_dog_clothes(prompt, image_path):
    """调用API生成狗狗衣服图片"""
    try:
        from openai import OpenAI

        # 初始化客户端
        client = OpenAI(
            base_url=API_URL,
            api_key=API_KEY,
        )

        # 将图片转换为base64
        base64_image = image_to_base64(image_path)

        # 增强prompt，使生成的图片更符合狗狗衣服设计
        enhanced_prompt = f"为一只可爱的狗狗设计衣服，{prompt}。衣服应该合身、时尚、舒适。狗狗穿着衣服的全身照，高清，真实风格。"

        # 调用API生成图片
        imagesResponse = client.images.generate(
            model=MODEL,
            prompt=enhanced_prompt,
            size="2K",
            response_format="url",
            n=1,  # 每次生成1张，循环5次生成5张不同的图片
            extra_body={
                "image": f"data:image/png;base64,{base64_image}",
                "watermark": True,
                "strength": 0.8
            }
        )

        # 获取生成的图片URL
        if imagesResponse.data and len(imagesResponse.data) > 0:
            return imagesResponse.data[0].url
        else:
            return None

    except Exception as e:
        print(f"生成图片时出错: {str(e)}")
        return None


class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()

            # 替换模板中的URL
            html = HTML_CONTENT.replace('{{SERVER_URL}}', f'http://{get_local_ip()}:8000')
            self.wfile.write(html.encode())

        elif self.path == '/qr.png':
            self.send_response(200)
            self.send_header('Content-type', 'image/png')
            self.end_headers()

            # 生成二维码
            url = f'http://{get_local_ip()}:8000'
            qr = qrcode.make(url)

            # 保存到内存并发送
            img_io = BytesIO()
            qr.save(img_io, 'PNG')
            img_io.seek(0)
            self.wfile.write(img_io.getvalue())

        elif self.path == '/payment-qr':
            self.send_response(200)
            self.send_header('Content-type', 'image/jpeg')
            self.end_headers()

            # 读取收款码图片
            try:
                with open('payqrcode.jpg', 'rb') as f:
                    self.wfile.write(f.read())
            except FileNotFoundError:
                # 如果找不到收款码图片，返回一个提示图片或默认图片
                self.send_error(404, "收款码图片未找到")
            except Exception as e:
                self.send_error(500, f"读取收款码失败: {str(e)}")

        else:
            # 处理静态文件
            super().do_GET()

    def do_POST(self):
        if self.path == '/generate':
            self.handle_generate()

    def handle_generate(self):
        """处理生成图片的请求"""
        try:
            # 解析multipart/form-data
            content_type = self.headers.get('Content-Type')
            form = cgi.FieldStorage(
                fp=self.rfile,
                headers=self.headers,
                environ={'REQUEST_METHOD': 'POST'}
            )

            # 获取prompt
            prompt = form.getvalue('prompt')

            # 获取上传的图片
            file_item = form['image']
            if not file_item.filename:
                self.send_error_response('请上传图片文件')
                return

            # 保存上传的图片
            import uuid
            file_ext = os.path.splitext(file_item.filename)[1]
            filename = f"{uuid.uuid4().hex}{file_ext}"
            filepath = os.path.join(UPLOAD_DIR, filename)

            with open(filepath, 'wb') as f:
                f.write(file_item.file.read())

            # 生成5张图片
            generated_images = []
            for i in range(5):
                print(f"正在生成第 {i + 1} 张图片...")
                image_url = generate_dog_clothes(prompt, filepath)

                if image_url:
                    # 下载生成的图片
                    output_filename = f"{uuid.uuid4().hex}.png"
                    output_path = os.path.join(OUTPUT_DIR, output_filename)

                    if download_image(image_url, output_path):
                        # 返回图片的URL
                        img_url = f"/outputs/{output_filename}"
                        generated_images.append(img_url)

            # 返回成功响应
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()

            response = {
                'success': True,
                'images': generated_images
            }
            self.wfile.write(json.dumps(response).encode())

        except Exception as e:
            self.send_error_response(str(e))

    def send_error_response(self, error_message):
        """发送错误响应"""
        self.send_response(500)
        self.send_header('Content-type', 'application/json')
        self.end_headers()

        response = {
            'success': False,
            'error': error_message
        }
        self.wfile.write(json.dumps(response).encode())


def open_browser():
    """自动打开浏览器"""
    import time
    time.sleep(1.5)
    webbrowser.open('http://127.0.0.1:8000')


if __name__ == '__main__':
    PORT = 8000
    local_ip = get_local_ip()

    # 检查收款码图片是否存在
    if not os.path.exists('payqrcode.jpg'):
        print("\n⚠️  警告：未找到收款码图片（payqrcode.jpg）")
        print("请确保收款码图片在当前目录下\n")

    print("=" * 60)
    print("🐕 DoggyStyle - AI宠物服装设计系统")
    print("=" * 60)
    print(f"\n📱 手机访问: http://{local_ip}:{PORT}")
    print(f"💻 本机访问: http://127.0.0.1:{PORT}")
    print(f"\n📁 上传目录: {UPLOAD_DIR}")
    print(f"📁 输出目录: {OUTPUT_DIR}")
    print(f"\n💰 收款码: payqrcode.jpg")
    print(f"\n✨ 特色功能：")
    print("   • 智能AI设计，5款独特服装")
    print("   • 毛玻璃质感界面")
    print("   • 优雅的动效交互")
    print("   • 手机电脑同步")
    print(f"\n⚠️  使用提示：")
    print("1. 确保手机和电脑在同一WiFi网络")
    print("2. 上传清晰的狗狗全身照效果更好")
    print("3. 按 Ctrl+C 停止服务器\n")

    # 在新线程中打开浏览器
    threading.Thread(target=open_browser, daemon=True).start()

    # 启动服务器
    handler = CustomHandler

    # 允许访问uploads和outputs目录
    import os

    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    with socketserver.TCPServer(("", PORT), handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n👋 感谢使用 DoggyStyle，再见！\n")