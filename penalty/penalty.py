from microbit import *
import random

score = 0
shots = 5  # Number of penalty shots

# Display the goal posts with a goalkeeper in the middle
goal = [
    "90009",
    "90009",
    "90909",
    "90009",
    "90009"
]

# Function to show the goal with the goalkeeper at a specific position
def show_goal(keeper_pos):
    goalkeeper = [
        list(row) for row in goal
    ]
    for i in range(5):  # Modify the middle column to place the goalkeeper
        goalkeeper[i][keeper_pos] = '5'  # Goalkeeper is dimmer (5)
    display.show(Image(":".join(["".join(row) for row in goalkeeper])))

# Function to animate the ball moving toward the goal
def shoot_ball(direction):
    ball_positions = [1, 2, 3]  # Left, Middle, Right
    ball_pos = ball_positions[direction]

    # Animate the ball moving down
    for y in range(3, 5):
        frame = [
            "00000",
            "00000",
            "00000",
            "00000",
            "00000"
        ]
        frame[y] = frame[y][:ball_pos] + "9" + frame[y][ball_pos+1:]  # Ball
        display.show(Image(":".join(frame)))
        sleep(200)

# Main game loop for 5 shots
for _ in range(shots):
    display.show(Image.ARROW_N)  # Choose direction prompt
    sleep(1000)

    goalkeeper_pos = random.choice([1, 2, 3])  # 1 = left, 2 = middle, 3 = right
    show_goal(goalkeeper_pos)

    # Wait for user input
    while True:
        if button_a.is_pressed():
            player_shot = 1  # Left
            break
        elif button_b.is_pressed():
            player_shot = 3  # Right
            break

    shoot_ball(player_shot)

    # Check if goalkeeper saves the shot
    if player_shot == goalkeeper_pos:
        display.show(Image.NO)  # Shot saved!
    else:
        display.show(Image.YES)  # Goal scored!
        score += 1

    sleep(2000)

# Final score display
display.scroll("Score: {}".format(score))
# Write your code here :-)
