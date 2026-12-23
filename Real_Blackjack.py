# Graphical Blackjack (turtle)
# Keys: click a chip = bet, C = clear bet, SPACE = deal, H = hit, S = stand,
#       D = double down, Y = take insurance, N = no insurance / next hand

import turtle
from blackjack import build_deck, deal_card, hand_value, decide_winner, is_blackjack
SYMBOLS = {"hearts": "♥", "diamonds": "♦", "clubs": "♣", "spades": "♠"}

# ---------- Window ----------
screen = turtle.Screen()
screen.setup(900, 600)
screen.bgcolor("darkgreen")
screen.title("Blackjack")
screen.tracer(0)

# ---------- The pen that draws everything ----------
pen = turtle.Turtle()
pen.hideturtle()
pen.penup()
pen.speed(0)

# ---------- Sizes and positions ----------
CARD_W = 80
CARD_H = 110
CHIP_R = 25
CARD_GAP = 90
DEALER_Y = 70   # bottom edge of the dealer's cards
PLAYER_Y = -160  # bottom edge of the player's cards
CHIP_Y = -235    # height of the chip row
CHIP_SPACING = 70

# ---------- Chips we offer ----------
CHIP_VALUES = [5, 10, 20, 30, 40, 50]
CHIP_COLORS = {5: "red", 10: "blue", 20: "orange", 30: "purple", 40: "black", 50: "gold"}

# Draws a rounded rectangle with its bottom-left corner at (x, y).
# Used for the table, every card, and every card back.
def draw_rounded_rect(x, y, w, h, r, outline, fill):
    pen.goto(x + r, y)
    pen.setheading(0)
    pen.color(outline, fill)
    pen.pendown()
    pen.begin_fill()
    for length in (w, h, w, h):
        pen.forward(length - 2 * r)
        pen.circle(r, 90)
    pen.end_fill()
    pen.penup()

# Draws the green table with a brown border and the DEALER / PLAYER labels.
def draw_table():
    draw_rounded_rect(-420, -270, 840, 540, 30, "saddlebrown", "forestgreen")
    pen.color("white")
    pen.goto(-390, 205)
    pen.write("DEALER", font=("Arial", 16, "bold"))
    pen.goto(-390, -250)
    pen.write("PLAYER", font=("Arial", 16, "bold"))

# Draws one card at (x, y). If face_up is False it draws a blue card back instead.
def draw_card(x, y, card, face_up=True):
    if not face_up:
        draw_rounded_rect(x, y, CARD_W, CARD_H, 10, "black", "navy")
        return

    rank = card[0]
    symbol = SYMBOLS[card[1]]

    if card[1] == "hearts" or card[1] == "diamonds":
        color = "red"
    else:
        color = "black"

    draw_rounded_rect(x, y, CARD_W, CARD_H, 10, "black", "white")

    pen.color(color)
    pen.goto(x + 8, y + CARD_H - 28)
    pen.write(rank + symbol, font=("Arial", 13, "bold"))

    pen.goto(x + CARD_W / 2, y + CARD_H / 2 - 18)
    pen.write(symbol, align="center", font=("Arial", 32, "normal"))

# Draws a whole hand centered on the screen. hide_second=True turns the 2nd card face down.
def draw_hand(hand, y, hide_second=False):
    hand_width = (len(hand) - 1) * CARD_GAP + CARD_W
    x = -hand_width / 2
    for i in range(len(hand)):
        if hide_second and i == 1:
            draw_card(x, y, hand[i], face_up=False)
        else:
            draw_card(x, y, hand[i])
        x = x + CARD_GAP

# Returns the x position (center) of chip number i. Used for drawing AND for click detection.
def chip_x(i):
    return -175 + i * CHIP_SPACING


# Draws one round chip with its dollar amount, centered at (x, y).
def draw_chip(x, y, value):
    color = CHIP_COLORS[value]

    pen.pensize(3)
    pen.color("white", color)
    pen.goto(x, y - CHIP_R)
    pen.setheading(0)
    pen.pendown()
    pen.begin_fill()
    pen.circle(CHIP_R)
    pen.end_fill()
    pen.penup()

    pen.pensize(1)
    pen.goto(x, y - (CHIP_R - 6))
    pen.pendown()
    pen.circle(CHIP_R - 6)
    pen.penup()

    pen.color("white")
    pen.goto(x, y - 8)
    pen.write("$" + str(value), align="center", font=("Arial", 12, "bold"))


# Draws all six betting chips in a row.
def draw_chips():
    for i in range(len(CHIP_VALUES)):
        draw_chip(chip_x(i), CHIP_Y, CHIP_VALUES[i])

# Writes the player's total, chips, bet, the message, and the dealer's total (when the hand is done).
def draw_info():
    pen.color("white")

    if len(player) > 0:
        pen.goto(-390, -225)
        pen.write("Total: " + str(hand_value(player)), font=("Arial", 14, "bold"))

    pen.goto(230, -225)
    pen.write("Chips: $" + str(chips), font=("Arial", 14, "bold"))

    pen.goto(230, -250)
    pen.write("Bet: $" + str(bet), font=("Arial", 14, "bold"))

    pen.goto(0, 15)
    pen.write(message, align="center", font=("Arial", 16, "bold"))

    if state == "done":
        pen.goto(-390, 180)
        pen.write("Dealer: " + str(hand_value(dealer)), font=("Arial", 14, "bold"))


# Clears everything and redraws the whole screen from the current variables.
# Called after every change.
def draw_screen():
    pen.clear()
    draw_table()
    draw_hand(dealer, DEALER_Y, hide_second=(state == "playing" or state == "insurance"))
    draw_hand(player, PLAYER_Y)
    draw_chips()
    draw_info()
    screen.update()


# Runs when the mouse is clicked. If a chip was clicked (and we are betting), add it to the bet.
def on_click(x, y):
    global bet
    if state != "betting":
        return
    for i in range(len(CHIP_VALUES)):
        dx = x - chip_x(i)
        dy = y - CHIP_Y
        if dx * dx + dy * dy <= CHIP_R * CHIP_R:
            value = CHIP_VALUES[i]
            if bet + value <= chips:
                bet = bet + value
            draw_screen()


# C key: set the bet back to 0 (only while betting).
def clear_bet():
    global bet
    if state != "betting":
        return
    bet = 0
    draw_screen()


# Returns how many chips the insurance bet wins (+) or loses (-).
# Dealer has Blackjack: win 2 to 1. Otherwise: lose the insurance bet.
def insurance_result(amount, dealer_has_blackjack):
    if dealer_has_blackjack:
        return amount * 2
    else:
        return -amount


# SPACE key: starts a hand. Makes a fresh deck, deals 2 cards each,
# then offers insurance if the dealer shows an Ace, otherwise starts the hand.
def deal():
    global deck, player, dealer, state, message, insurance
    if state != "betting" or bet == 0:
        return
    deck = build_deck()
    player = []
    dealer = []
    insurance = 0
    deal_card(deck, player)
    deal_card(deck, dealer)
    deal_card(deck, player)
    deal_card(deck, dealer)

    if dealer[0][0] == "A" and bet // 2 >= 1 and chips >= bet + bet // 2:
        state = "insurance"
        message = "Dealer shows an Ace. Insurance $" + str(bet // 2) + "?   Y = Yes    N = No"
        draw_screen()
    else:
        start_play()


# Y key: take insurance (half of the bet), then continue the hand.
def take_insurance():
    global insurance
    if state != "insurance":
        return
    insurance = bet // 2
    start_play()


# N key has two jobs: "no insurance" during the insurance question, "next hand" after a hand.
def press_n():
    if state == "insurance":
        start_play()
    elif state == "done":
        next_hand()


# Settles insurance, checks for natural Blackjacks, otherwise lets the player hit / stand / double.
def start_play():
    global state, message, chips
    dealer_bj = is_blackjack(dealer)
    if insurance > 0:
        chips = chips + insurance_result(insurance, dealer_bj)

    if dealer_bj and is_blackjack(player):
        end_round("push", "Both have Blackjack - push.", 0)
    elif dealer_bj:
        end_round("dealer", "Dealer has Blackjack.", -bet)
    elif is_blackjack(player):
        end_round("player", "Blackjack! You win 3 to 2.", bet * 3 // 2)
    else:
        state = "playing"
        message = "H = Hit    S = Stand    D = Double Down"
        if insurance > 0:
            message = "No dealer Blackjack - insurance lost.   " + message
        draw_screen()


# Ends the hand: adds the chips won (+) or lost (-), shows the message, switches to "done".
def end_round(result, text, change):
    global chips, state, message
    chips = chips + change
    state = "done"
    if chips == 0:
        message = text + "  Out of chips - game over!"
    else:
        message = text + "  Press N for the next hand"
    draw_screen()


# H key: give the player one more card. Bust ends the hand; 21 stands automatically.
def hit():
    if state != "playing":
        return
    deal_card(deck, player)
    if hand_value(player) > 21:
        end_round("dealer", "Bust! You lose.", -bet)
    elif hand_value(player) == 21:
        stand()
    else:
        draw_screen()


# S key: the dealer plays (hits until 17 or more), then we decide who won.
def stand():
    if state != "playing":
        return
    while hand_value(dealer) < 17:
        deal_card(deck, dealer)
    result = decide_winner(hand_value(player), hand_value(dealer))
    if result == "player":
        end_round("player", "You win!", bet)
    elif result == "dealer":
        end_round("dealer", "Dealer wins.", -bet)
    else:
        end_round("push", "Push - it's a tie.", 0)


# D key: only on the first two cards and only if the player can afford it.
# Doubles the bet, gives exactly one more card, then the player must stand.
def double_down():
    global bet, message
    if state != "playing" or len(player) != 2:
        return
    if chips < bet * 2:
        message = "Not enough chips to double down - press H or S"
        draw_screen()
        return
    bet = bet * 2
    deal_card(deck, player)
    if hand_value(player) > 21:
        end_round("dealer", "Bust! You lose.", -bet)
    else:
        stand()


# N key after a hand: clear the hands and the bet and go back to betting.
def next_hand():
    global player, dealer, bet, state, message
    if state != "done" or chips == 0:
        return
    player = []
    dealer = []
    bet = 0
    state = "betting"
    message = "Click chips to bet, then press SPACE to deal"
    draw_screen()


# ---------- Starting values of the game ----------
chips = 100
bet = 0
insurance = 0
state = "betting"
message = "Click chips to bet, then press SPACE to deal"
deck = build_deck()
player = []
dealer = []

draw_screen()

# ---------- Connect clicks and keys to functions ----------
screen.onclick(on_click)
screen.onkey(clear_bet, "c")
screen.onkey(deal, "space")
screen.onkey(hit, "h")
screen.onkey(stand, "s")
screen.onkey(double_down, "d")
screen.onkey(take_insurance, "y")
screen.onkey(press_n, "n")
screen.listen()
screen.mainloop()