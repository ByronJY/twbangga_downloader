import time
import os
import urllib.request as req
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


# 字幕格式
def sub_chose(id):
    if id == '0':
        return "華語字幕"
    elif id == '1':
        return "臺灣台語漢字字幕"
    elif id == '2':
        return "臺灣台語羅馬字字幕"
    else:
        print("錯誤參數，使用預設")
        return "臺灣台語漢字字幕"

# 檔案寫入(下載)
def download_video(src, path):
    if not os.path.isfile(path):
        video = req.urlopen(src).read()
        #print(path)
        with open(path, "wb") as f:
            f.write(video)
    else:
        print("　-> 檔案已存在")
        time.sleep(0.5)
        pass

# 檢查路徑是否存在，若不存在則建立
def try_make_dir(path):
    try:
        folder = os.mkdir(path)
    except FileExistsError:
        print(f"{path} 路徑已存在")



###############################           主程式           ###############################
def main():
    options = Options() 
    options.add_argument('--headless')  # 啟動Headless 無頭
    options.add_argument('--disable-gpu') #關閉GPU 避免某些系統或是網頁出錯
    options.add_argument("--mute-audio")
    options.add_argument('disable-infobars')
    options.add_argument('--ignore-certificate-errors')
    options.add_argument('--ignore-ssl-errors')
    options.add_argument('window-size=3000x3000')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    options.add_experimental_option("prefs", {"profile.password_manager_enabled": False, "credentials_enable_service": False})


    #NOW_DIR = os.path.abspath(os.getcwd())
    NOW_DIR = os.path.dirname(os.path.realpath(__file__))

    print("""

＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
　　教育部臺灣台語動畫網　下載器
＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝＝
""")

    while(True):
        print("""
輸入動畫主題網址
(例：https://twbangga.moe.edu.tw/animation/E51312E4-E07A-EF11-BC94-005056B2D58D)
或輸入「-1」結束""")
        twbangga_link = input("> ")

        if twbangga_link == '-1':
            break
        elif twbangga_link[0:38] != "https://twbangga.moe.edu.tw/animation/":
            print("△錯誤的網址格式")
            continue


        driver = webdriver.Chrome(options=options)
        driver.set_window_size(3000, 3000)
        wait = WebDriverWait(driver, 8)
        driver.get(twbangga_link)

        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "full-ep-container")))
        driver.execute_script("window.scrollBy(0, document.body.scrollHeight);")
        anime_title = driver.find_element(By.XPATH, "//main//div//p").text
        ep_titles = [ ep.text for ep in driver.find_elements(By.XPATH, "//div[@class='ep']//div//a//span")]
        ep_links = [ ep.get_attribute('href') for ep in driver.find_elements(By.XPATH, "//div[@class='ep']/a")]
        total = len(ep_titles)

        print(anime_title)
            
        print("""選擇字幕：
０）華語字幕
１）臺灣台語漢字字幕
２）臺灣台語羅馬字字幕""")
        subtitle = sub_chose( input("（預設：１）> "))
        DOWNLOAD_DIR = os.path.join(NOW_DIR, f"{anime_title}（{subtitle}）")
        try_make_dir(DOWNLOAD_DIR)
        

        for id in range(len(ep_links)):
            driver.get(ep_links[id])

            try:
                wait.until(EC.presence_of_element_located((By.XPATH , f"//button[@aria-label='臺灣台語羅馬字字幕']")))
            except:
                print(f"△無字幕選項 {ep_titles[id]}", end=' ')
                
            else:
                action = driver.find_element(By.XPATH , f"//button[@aria-label='{subtitle}']").click()
                wait.until(EC.presence_of_element_located((By.TAG_NAME, "video")))
                print(ep_titles[id], end=' ')

            finally:
                video_src = driver.find_element(By.XPATH, "//video/source").get_attribute("src")
                print(video_src)
                path = os.path.join(DOWNLOAD_DIR, f"{ep_titles[id]}{video_src[video_src.rfind('.'):]}")
                print("({:>2}/{:^2})".format(id+1, total) + f" {path}")
                download_video(video_src, path)

        driver.quit()
        print("下載完成")



if __name__ == "__main__":
    main()