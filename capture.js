const puppeteer = require('puppeteer-core');
const path = require('path');
const { execSync } = require('child_process');

async function captureHTML() {
    console.log('🚀 브라우저 시작 중...');
    
    // Chrome 경로 찾기
    let executablePath;
    try {
        executablePath = execSync('which google-chrome || which chromium-browser || which chromium').toString().trim();
    } catch (e) {
        console.error('Chrome/Chromium을 찾을 수 없습니다.');
        process.exit(1);
    }
    
    const browser = await puppeteer.launch({
        headless: 'new',
        executablePath,
        args: ['--no-sandbox', '--disable-setuid-sandbox']
    });
    
    const page = await browser.newPage();
    
    // 뷰포트 설정
    await page.setViewport({
        width: 600,
        height: 900,
        deviceScaleFactor: 2 // 고해상도
    });
    
    // HTML 파일 로드
    const htmlPath = path.join(__dirname, '총회안내.html');
    await page.goto(`file://${htmlPath}`, {
        waitUntil: 'networkidle0'
    });
    
    console.log('📄 HTML 파일 로드 완료');
    
    // 컨테이너 요소 찾기
    const element = await page.$('.container');
    
    if (element) {
        // 요소만 캡처
        await element.screenshot({
            path: '월곶신협_총회안내.png',
            type: 'png'
        });
        console.log('✅ 이미지 저장 완료: 월곶신협_총회안내.png');
    } else {
        // 전체 페이지 캡처
        await page.screenshot({
            path: '월곶신협_총회안내.png',
            type: 'png',
            fullPage: true
        });
        console.log('✅ 이미지 저장 완료: 월곶신협_총회안내.png');
    }
    
    await browser.close();
    console.log('🎉 완료!');
}

captureHTML().catch(console.error);
