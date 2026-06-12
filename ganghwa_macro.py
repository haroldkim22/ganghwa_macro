import pyautogui
import time
import pyperclip
import re
import keyboard
import sys

# 설정한 레벨이 되면 중지하고 판매 여부를 묻는 코드

# --- ★ 설정값 ★ ---
# 김동연 님의 골드 범위 (200만 ~ 400만)
min_gold = 6000000    # 최소 골드
max_gold = 9000000    # 최대 골드

target_level = 11     # 목표 레벨 (이 레벨이 되면 팝업을 띄우고 멈춤)
# ------------------

upgrade = "/강화"
sell = "/판매"

middelay = 0.05       
check_delay = 1.0     
chat_area_offset = 150 

print(f"[{'안전 확인형'}] 매크로 시작")
print(f"💰 내 재산({min_gold:,} ~ {max_gold:,})G 인식 중...")
print(f"🎯 {target_level}강 도달 시 [팝업창]을 띄워 멈춥니다.")
print("종료하려면 [ESC] 키를 누르세요.")
time.sleep(2)

input_pos = pyautogui.position()

def parse_chat_data(text):
    lines = text.split('\n')
    
    # 최신 메시지부터 거꾸로 탐색
    for i in range(len(lines) - 1, -1, -1):
        line = lines[i]
        
        # 1. '남은 골드'가 있는 줄 찾기
        if "💰남은 골드" in line:
            gold_match = re.search(r"([\d,]+)G", line)
            if gold_match:
                current_gold = int(gold_match.group(1).replace(',', ''))
                
                # 2. 내 골드 범위인지 확인
                if min_gold <= current_gold <= max_gold:
                    
                    # 3. 위로 20줄 훑어서 레벨 찾기
                    search_limit = max(0, i - 20)
                    for j in range(i, search_limit, -1):
                        search_line = lines[j]
                        
                        # (1) 강화 성공 패턴 (+X → +Y)
                        success_match = re.search(r"\+(\d+)\s*→\s*\+(\d+)", search_line)
                        if success_match:
                            return int(success_match.group(2)), current_gold
                        
                        # (2) 강화 유지/실패 패턴 (『[+X] ...』)
                        maintain_match = re.search(r"『\[\+(\d+)\]", search_line)
                        if maintain_match:
                            return int(maintain_match.group(1)), current_gold
                        
                        # (3) ★중요★ 획득 검 메시지 (⚔️획득 검: [+X])
                        # 이 로그가 가장 정확할 때가 많음
                        acquire_match = re.search(r"⚔️획득 검:\s*\[\+(\d+)\]", search_line)
                        if acquire_match:
                             return int(acquire_match.group(1)), current_gold

                        # (4) 0강 초기화
                        if "획득 검: [+0]" in search_line or "『[+0]" in search_line:
                             return 0, current_gold

    return None, None

try:
    while True:
        if keyboard.is_pressed('esc'): break

        # 1. 강화 시도
        pyperclip.copy(upgrade)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(middelay)
        pyautogui.press('enter')
        time.sleep(middelay)
        pyautogui.press('enter')
        
        if keyboard.is_pressed('esc'): break

        # 2. 결과 대기
        time.sleep(check_delay)

        # 3. 채팅창 읽기
        pyautogui.click(input_pos.x, input_pos.y - chat_area_offset)
        time.sleep(0.05)
        pyautogui.hotkey('ctrl', 'a')
        time.sleep(0.05)
        pyautogui.hotkey('ctrl', 'c')
        time.sleep(0.05)
        pyautogui.click(input_pos)
        
        # 4. 분석
        chat_text = pyperclip.paste()
        detected_level, detected_gold = parse_chat_data(chat_text)
        
        # 5. 판단
        if detected_level is not None:
            print(f"🔎 현재상태: {detected_level}강 / {detected_gold:,} G")
            
            # ★★★ 목표 레벨 도달 시 팝업 띄우기 ★★★
            if detected_level >= target_level:
                print(f"\n🎉 {detected_level}강 달성! 사용자의 선택을 기다립니다 (팝업)...")
                
                # 윈도우 알림음
                print('\a')
                
                # 화면 중앙에 팝업창 띄움 (여기서 코드가 완전히 멈춤)
                # 사용자가 버튼을 누를 때까지 넘어가지 않음
                choice = pyautogui.confirm(
                    text=f"축하합니다! {detected_level}강에 도달했습니다.\n어떻게 하시겠습니까?",
                    title=f"{detected_level}강 달성 알림",
                    buttons=['판매하고 재시작', '종료', '계속 강화(무시)']
                )
                
                if choice == '판매하고 재시작':
                    print(">> 판매를 선택하셨습니다. 판매 후 다시 시작합니다.")
                    # 채팅창 포커스 다시 잡기
                    pyautogui.click(input_pos)
                    time.sleep(0.5)
                    
                    # 판매 2회 실행
                    for _ in range(2):
                        pyperclip.copy(sell)
                        pyautogui.hotkey('ctrl', 'v')
                        time.sleep(middelay)
                        pyautogui.press('enter')
                        time.sleep(middelay)
                        pyautogui.press('enter')
                        time.sleep(0.2)
                    time.sleep(1)
                    
                elif choice == '종료':
                    print(">> 종료를 선택하셨습니다.")
                    sys.exit()
                    
                elif choice == '계속 강화(무시)':
                    print(">> 계속 강화를 선택하셨습니다. (목표 레벨 무시)")
                    # 채팅창 포커스 다시 잡기
                    pyautogui.click(input_pos)
                    time.sleep(0.5)
                    pass # 루프 계속 돎

            else:
                # 목표 미달 -> 계속 강화
                pass
                
        else:
            print("⚠️ (인식 안됨 - 계속 진행)")

except KeyboardInterrupt:
    print("\n매크로 종료")
