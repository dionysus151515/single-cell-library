from playwright.sync_api import sync_playwright
import time

def fetch_wechat_article(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        print("正在访问文章...")
        page.goto(url, wait_until="networkidle", timeout=60000)

        # 等待页面加载
        time.sleep(3)

        # 获取文章标题
        try:
            title = page.locator("#activity-name").inner_text()
            print(f"\n文章标题: {title}\n")
        except:
            title = "无法获取标题"

        # 获取文章内容
        try:
            content = page.locator("#js_content").inner_text()
            print("=" * 80)
            print(content)
            print("=" * 80)

            # 保存到文件
            with open("article_content.txt", "w", encoding="utf-8") as f:
                f.write(f"标题: {title}\n\n")
                f.write(content)

            print("\n文章内容已保存到 article_content.txt")

        except Exception as e:
            print(f"获取内容失败: {e}")

        # 保持浏览器打开一段时间以便查看
        time.sleep(5)
        browser.close()

if __name__ == "__main__":
    url = "https://mp.weixin.qq.com/s/Ro-2NMlK6hHBLBIngcDkHw"
    fetch_wechat_article(url)
