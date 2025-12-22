import adafruit_display_text.label
import board
import displayio
import framebufferio
import rgbmatrix
import terminalio
import digitalio
import random
import time

# 전역변수 선언
counter = 0
scoreApple = 0
delayTimer = 0.1

scroll_label = None
scroll_speed = 1
scroll_width = 0
scroll_active = False

displayio.release_displays()   # display 초기화

matrix = rgbmatrix.RGBMatrix(
    width=64, height=32, bit_depth=1,   # 64x32 LED_matrix를 사용하기에, 너비와 높이를 다음과 같이 설정
    rgb_pins=[board.GP2, board.GP3, board.GP4, board.GP5, board.GP6, board.GP7],   # rgb pin 배선 설정
    addr_pins=[board.GP26, board.GP27, board.GP28, board.GP22],					   # addr pin 배선 설정
    clock_pin=board.GP8, latch_pin=board.GP10, output_enable_pin=board.GP9)		   # lat / oe / clk pin 배선 설정

# 사과 이모지 제작
apple = [
 [0,0,0,0,0,0,0,3,3,0],
 [0,0,0,0,0,3,3,3,3,3],
 [0,0,0,0,3,3,0,3,3,0],
 [0,0,0,1,1,1,1,0,0,0],
 [0,0,1,1,1,1,1,1,0,0],
 [0,1,1,1,1,1,1,1,1,0],
 [0,1,1,1,1,1,1,1,1,0],
 [0,1,1,1,1,1,1,1,1,0],
 [0,0,1,1,1,1,1,1,0,0],
 [0,0,0,1,1,1,1,0,0,0],
]

def make_scroller(text, y=28, color=0x00FF00, speed=1, start_x=20):
    # 함수 안에서 사용하는 변수가 전역변수와 같은 변수임을 선언합니다.
    global scroll_label, scroll_speed, scroll_width
    
    # 기존 label에 데이터가 있을 시, 기존 데이터를 삭제
    if scroll_label is not None:
        if scroll_label in g:
            g.remove(scroll_label)

    # 삭제 후, 다시 문장 생성
    scroll_label = adafruit_display_text.label.Label(
        terminalio.FONT,
        color=color,
        text=text
    )

    scroll_label.y = y
    scroll_label.x = start_x

    scroll_width = len(text) * 6
    scroll_speed = speed

    g.append(scroll_label)
    
def update_scroller():
    # 함수 안에서 사용하는 변수가 전역변수와 같은 변수임을 선언합니다.
    global scroll_label, scroll_speed, scroll_width

    # label 값에 입력된 내용이 없을 시, 끝내기
    if scroll_label is None:
        return

    scroll_label.x -= scroll_speed

    # 화면 왼쪽을 완전히 벗어나면 리셋
    if scroll_label.x + scroll_width < 44 :
        scroll_label.x = 60
        
def stop_scroller():
    # 함수 안에서 사용하는 변수가 전역변수와 같은 변수임을 선언합니다.
    global scroll_label, scroll_active
    
    # 문장 데이터가 있을 때, 객체 및 스크롤 기능 삭제
    if scroll_label is not None:
        if scroll_label in g:
            g.remove(scroll_label)
        scroll_label = None
    scroll_active = False

display = framebufferio.FramebufferDisplay(matrix, auto_refresh=False)

# 사용 버튼 핀, 입/출력, 풀업저항 설정
sw1 = digitalio.DigitalInOut(board.GP16)
sw1.direction = digitalio.Direction.INPUT
sw1.pull = digitalio.Pull.UP

sw2 = digitalio.DigitalInOut(board.GP17)
sw2.direction = digitalio.Direction.INPUT
sw2.pull = digitalio.Pull.UP

sw3 = digitalio.DigitalInOut(board.GP18)
sw3.direction = digitalio.Direction.INPUT
sw3.pull = digitalio.Pull.UP

sw4 = digitalio.DigitalInOut(board.GP19)
sw4.direction = digitalio.Direction.INPUT
sw4.pull = digitalio.Pull.UP

worm = [(31, 10), (30, 10), (29, 10)]
direction = "RIGHT"

game_over = False

randomX = random.randint(0, 63)
randomY = random.randint(2, 19)

# 이모지에 사용할 색상 설정
emoji_bitmap = displayio.Bitmap(64, 32, 4)
emoji_palette = displayio.Palette(4)
emoji_palette[0] = 0x000000 # LED 끄기
emoji_palette[1] = 0xEE0000 # 빨간색
emoji_palette[2] = 0x007FFF # 파란색
emoji_palette[3] = 0x00FF00 # 초록색
emoji_tile = displayio.TileGrid(emoji_bitmap, pixel_shader=emoji_palette)

# 제작해둔 이모지 출력하는 함수
def draw_emoji(emoji, start_x, start_y):
    for y in range(len(emoji)):
        for x in range(len(emoji[0])):
            color = emoji[y][x]
            if color != 0:
                screen_x = start_x + x
                screen_y = start_y + y

                if 0 <= screen_x < 64 and 0 <= screen_y < 32:
                    emoji_bitmap[screen_x, screen_y] = color

# 점수 확인하는 문장 설정
scoreText = f"score:{scoreApple}"
score = adafruit_display_text.label.Label(
    terminalio.FONT,
    color=emoji_palette[1],
    text = scoreText)
score.x = 14
score.y = 26        
                    
g = displayio.Group()		# 그룹 생성
g.append(emoji_tile)
g.append(score)
display.root_group = g		# 그룹 내 레이어들을 display에 출력

# 지렁이(파란 LED) 이동
def move_worm():
    headX, headY = worm[0]
    if direction == "RIGHT":
        new = (headX + 1, headY)
    elif direction == "LEFT":
        new = (headX - 1, headY)
    elif direction == "UP":
        new = (headX, headY - 1)
    elif direction == "DOWN":
        new = (headX, headY + 1)
        
    worm.insert(0, new)
    worm.pop()

while True:
    # game_over 상태라면, (boolean 값이 true 라면)
    if game_over:
        emoji_bitmap[randomX, randomY] = 0
        
        # 아래 입력한 문구 스크롤되며 출력되도록 설정
        if not scroll_active:
            make_scroller("Press Any Button To Play Again", y=11, color=0x0000FF)
            scroll_active = True
            
        if scroll_active == True:
            update_scroller()
        
        display.refresh(target_frames_per_second=10, minimum_frames_per_second=1)
        
        # 아무 버튼 클릭했을 때, 다시 게임 시작할 수 있도록 리셋
        if sw1.value == False or sw2.value == False or sw3.value == False or sw4.value == False:
            stop_scroller()
            scoreApple = 0
            delayTimer = 0.1
            game_over = False
            worm = [(31, 10), (30, 10), (29, 10)]
            randomX = random.randint(0, 63)
            randomY = random.randint(2, 19)
            direction = "RIGHT"
        continue
    
    emoji_bitmap.fill(0)
    
    # 벽 생성
    for i in range(64):
        emoji_bitmap[i, 1] = 3
        emoji_bitmap[i, 20] = 3
    
    # 점수판 왼쪽에 사과 모양 출력
    draw_emoji(apple, 2, 22)
    
    # 랜덤 사과(빨간 LED 1칸) 출력
    emoji_bitmap[randomX, randomY] = 1
    
    # 버튼에 따라 지렁이 움직이는 방향 수정
    if game_over == False:
        if sw1.value == False:
            if direction == "UP" or direction == "DOWN":
                direction = "LEFT"
        if sw2.value == False:
            if direction == "UP" or direction == "DOWN":
                direction = "RIGHT"
        if sw3.value == False:
            if direction == "LEFT" or direction == "RIGHT":
                direction = "UP"
        if sw4.value == False:
            if direction == "LEFT" or direction == "RIGHT":
                direction = "DOWN"
        
    move_worm()
    
    headX, headY = worm[0]
    
    # 지렁이가 벽에 부딪히면 gameover
    if headX < 0 or headX >= 64 or headY < 2 or headY >= 20:
        game_over = True
        continue
        
    # 지렁이의 머리가 지렁이 몸에 부딪히면 gameover
    if (headX, headY) in worm[1:]:
        game_over = True
        continue
    
    # 지렁이가 사과를 먹었을 때, 새롭게 사과를 생성하고, 지렁이 길이 늘리기
    if headX == randomX and headY == randomY:
        randomX = random.randint(0, 63)
        randomY = random.randint(2, 19)
        worm.append(worm[-1])
        scoreApple+=1
        # 점수가 3의 배수일 때, 지렁이의 움직이는 속도가 빨라집니다 (총 5회 제한)
        if scoreApple <= 15 and scoreApple % 3 == 0:
            delayTimer -= 0.01
            print(delayTimer)
        
    score.text = f"score:{scoreApple}"
    
    for x, y in worm:
        emoji_bitmap[x, y] = 2

    for x, y in worm:
        emoji_bitmap[x, y] = 2
        
    display.refresh() # FPS 설정 없이 호출
    
    # 뱀이 움직이는 속도를 조절하는 핵심 부분
    time.sleep(delayTimer)




