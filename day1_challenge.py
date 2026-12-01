print("Welcome to the Pong Game!")
player_name = input("Enter your name: ")
score = int(input("Enter your score: "))
score = score + 1
print(player_name)
print(score)

player1_score = 5
player2_score = 3

if player1_score > player2_score:
    print("Player 1 is winning!")
elif player1_score == player2_score:
    print("It's a tie!")
else:
    print("Player 2 is winning!")

if score > 5:
    print("You're doing great!")
elif score < 5:
    print("You're getting started!")
else:
    print("You're halfway there!")