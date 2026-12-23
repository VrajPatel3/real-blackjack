import random

PART = "game"

RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
SUITS = ["hearts", "diamonds", "clubs", "spades"]
STARTING_CHIPS = 100


def new_deck():
    deck = []
    for suit in SUITS:
        for rank in RANKS:
            card = (rank, suit)
            deck.append(card)
    return deck


def build_deck():
    deck = new_deck()
    random.shuffle(deck)
    return deck


def card_value(card):
    rank = card[0]
    if rank in ("J", "Q", "K"):       # capital J (the old code had a small j)
        return 10
    elif rank == "A":
        return 11
    else:
        return int(rank)


def hand_value(hand):
    total = 0
    aces = 0
    for card in hand:                 # ONE loop: add the value and count aces
        total = total + card_value(card)
        if card[0] == "A":
            aces = aces + 1

    while total > 21 and aces > 0:    # AFTER the loop, fix the aces
        total = total - 10
        aces = aces - 1

    return total                      # return the real total (not 0)

def deal_card(deck, hand):
    card = deck.pop()
    hand.append(card)


def show_hand(name, hand, hide_second=False):
    card_names = []
    for card in hand:
        card_name = card[0] + " of " + card[1]
        card_names.append(card_name)

    if hide_second:
        print(name + ": " + card_names[0] + ", [hidden]")
    else:
        cards = ", ".join(card_names)
        total = hand_value(hand)
        print(name + ": " + cards + " (total " + str(total) + ")")


def player_turn(deck, hand):
    while hand_value(hand) < 21:
        choice = input("Hit or stand? (h/s): ").strip().lower()

        if choice == "h":
            deal_card(deck, hand)
            show_hand("You", hand)

        elif choice == "s":
            break

        else:
            print("Please type h or s.")
    return hand_value(hand)


# ------------------------------------------------------------------------------
# PART 6: THE DEALER'S TURN                                       (run PART = 6)
# ------------------------------------------------------------------------------
# WHAT YOU'RE LEARNING:
#   - A while loop whose test is a rule, not a question: no input() at all.
#   - Reusing your own functions: deal_card, show_hand, hand_value.
#
# Hit while the total is under 17, showing the hand after each hit.
# Return the final total.

def dealer_turn(deck, hand):
    while hand_value(hand) < 17:
        deal_card(deck, hand)
        show_hand("Dealer", hand)
    return hand_value(hand)


def decide_winner(player_total, dealer_total):
    if player_total > 21:
        return "dealer"

    elif dealer_total > 21:
        return "player"

    elif player_total > dealer_total:
        return "player"

    elif dealer_total > player_total:
        return "dealer"

    else:
        return "push"

def get_bet(chips):
    while True:
        text = input("You have " + str(chips) + " chips. Bet (1-" + str(chips) + "): ").strip()

        try:
            bet = int(text)
        except ValueError:
            print("Please type a whole number.")
            continue

        if bet < 1 or bet > chips:
            print("Your bet must be from 1 to " + str(chips) + ".")
        else:
            return bet


def is_blackjack(hand):
    return len(hand) == 2 and hand_value(hand) == 21



def play_round(chips):
    bet = get_bet(chips)

    deck = build_deck()
    player = []
    dealer = []
    deal_card(deck, player)
    deal_card(deck, dealer)
    deal_card(deck, player)
    deal_card(deck, dealer)

    print()
    show_hand("Dealer", dealer, True)
    show_hand("You", player)

    player_natural = is_blackjack(player)
    dealer_natural = is_blackjack(dealer)
    if player_natural or dealer_natural:
        show_hand("Dealer", dealer)
        if player_natural and dealer_natural:
            print("Both of you have Blackjack - push.")
            return "push", 0
        elif player_natural:
            print("Blackjack! You win 3 to 2.")
            return "player", bet * 3 // 2
        else:
            print("Dealer has Blackjack.")
            return "dealer", -bet

    doubled = False
    if chips >= bet * 2:
        answer = input("Double down? (y/n): ").strip().lower()
        if answer == "y":
            bet = bet * 2
            deal_card(deck, player)
            show_hand("You", player)
            print("Bet doubled to " + str(bet) + ". One card only, then you stand.")
            doubled = True

    if doubled:
        player_total = hand_value(player)
    else:
        player_total = player_turn(deck, player)

    if player_total > 21:
        print("Bust! You went over 21.")
        return "dealer", -bet

    print("\nDealer reveals...")
    show_hand("Dealer", dealer)
    dealer_total = dealer_turn(deck, dealer)
    if dealer_total > 21:
        print("Dealer busts!")

    result = decide_winner(player_total, dealer_total)
    if result == "player":
        print("You win!")
        return "player", bet
    elif result == "dealer":
        print("Dealer wins.")
        return "dealer", -bet
    else:
        print("Push - it's a tie.")
        return "push", 0


def main():
    print("=== Blackjack ===")
    chips = STARTING_CHIPS
    wins = 0
    losses = 0
    pushes = 0
    again = "y"
    while again == "y" and chips > 0:
        result, change = play_round(chips)
        chips = chips + change
        if result == "player":
            wins += 1
        elif result == "dealer":
            losses += 1
        else:
            pushes += 1
        print("Chips: " + str(chips))
        print("Record: " + str(wins) + "W - " + str(losses) + "L - " + str(pushes) + "P")

        if chips == 0:
            print("You are out of chips. Game over!")
        else:
            again = input("\nPlay again? (y/n): ").strip().lower()
    print("Thanks for playing! You finished with " + str(chips) + " chips.")


SYMBOLS = {"hearts": "♥", "diamonds": "♦", "clubs": "♣", "spades": "♠"}


def short(card):
    return card[0] + SYMBOLS.get(card[1], "?")


def show_rows(deck):
    for start in range(0, len(deck), 13):
        row = []
        for card in deck[start:start + 13]:
            row.append(short(card).rjust(4))
        print("   " + "".join(row))


def heading(text):
    print()
    print("=" * 60)
    print(text)
    print("=" * 60)


def check(ok, message):
    if ok:
        print("   PASS  " + message)
    else:
        print("   FAIL  " + message)
    return ok


def check_part1():
    print("\nPart 1 checks:")
    ordered = new_deck()
    shuffled = build_deck()
    results = [
        check(len(ordered) == 52, "new_deck() has 52 cards"),
        check(len(set(ordered)) == 52, "every card is different"),
        check(len(ordered) == 52 and ordered[0] == ("2", "hearts") and ordered[-1] == ("A", "spades"),
              "new_deck() is in order: ('2', 'hearts') first, ('A', 'spades') last"),
        check(sorted(shuffled) == sorted(ordered) and len(shuffled) == 52,
              "build_deck() has the same 52 cards"),
        check(len(shuffled) == 52 and shuffled != ordered, "build_deck() is shuffled"),
    ]
    return all(results)


def check_part2():
    print("\nPart 2 checks:")
    results = [
        check(card_value(("7", "clubs")) == 7, "a 7 is worth 7"),
        check(card_value(("10", "hearts")) == 10, "a 10 is worth 10"),
        check(card_value(("J", "diamonds")) == 10, "a J is worth 10"),
        check(card_value(("Q", "clubs")) == 10, "a Q is worth 10"),
        check(card_value(("K", "hearts")) == 10, "a K is worth 10"),
        check(card_value(("A", "spades")) == 11, "an A starts at 11"),
    ]
    return all(results)


def check_part3():
    print("\nPart 3 checks:")
    results = [
        check(hand_value([("K", "hearts"), ("9", "clubs")]) == 19, "K + 9 is 19"),
        check(hand_value([("A", "hearts"), ("K", "clubs")]) == 21, "A + K is 21"),
        check(hand_value([("A", "hearts"), ("A", "clubs")]) == 12, "A + A is 12, not 22"),
        check(hand_value([("A", "hearts"), ("A", "clubs"), ("K", "spades")]) == 12,
              "A + A + K is 12 - BOTH aces drop, so it needs a WHILE, not an if"),
        check(hand_value([("K", "hearts"), ("Q", "clubs"), ("5", "spades")]) == 25,
              "a bust is still a total (25)"),
    ]
    return all(results)


def check_part4():
    print("\nPart 4 checks:")
    d = [("2", "hearts"), ("3", "clubs")]
    h = []
    deal_card(d, h)
    return check(len(d) == 1 and h == [("3", "clubs")],
                 "deal_card moves the LAST card from the deck to the hand")


def check_part6():
    print("\nPart 6 checks:")
    if len(build_deck()) < 52:
        return check(False, "needs a full deck - finish Part 1 first")
    all_ok = True
    for _ in range(200):
        deck = build_deck()
        hand = [deck.pop(), deck.pop()]
        quiet_dealer(deck, hand)
        if hand_value(hand) < 17:
            all_ok = False
    return check(all_ok, "200 dealer turns all stop on 17 or more")


def quiet_dealer(deck, hand):
    # dealer_turn prints every hit; 200 of them would bury the check line.
    import builtins
    real_print = builtins.print
    builtins.print = lambda *args, **kwargs: None
    try:
        dealer_turn(deck, hand)
    finally:
        builtins.print = real_print


def check_part7():
    print("\nPart 7 checks:")
    results = [
        check(decide_winner(22, 18) == "dealer", "player bust -> dealer"),
        check(decide_winner(22, 23) == "dealer", "both bust -> dealer (the player busted first)"),
        check(decide_winner(20, 23) == "player", "dealer bust -> player"),
        check(decide_winner(19, 18) == "player", "higher total wins"),
        check(decide_winner(17, 20) == "dealer", "higher total wins"),
        check(decide_winner(18, 18) == "push", "same total is a push"),
    ]
    return all(results)


def check_part9():
    print("\nPart 9 checks:")
    results = [
        check(is_blackjack([("A", "hearts"), ("K", "clubs")]) == True, "A + K is Blackjack"),
        check(is_blackjack([("10", "hearts"), ("J", "clubs")]) == False, "10 + J is 20, not Blackjack"),
        check(is_blackjack([("7", "hearts"), ("7", "clubs"), ("7", "spades")]) == False,
              "7 + 7 + 7 is 21 but it is three cards, so NOT Blackjack"),
    ]
    return all(results)


def demo_part1():
    heading("PART 1 - BUILD THE DECK")
    deck = new_deck()
    print("new_deck() gave back " + str(len(deck)) + " cards.")
    if len(deck) == 0:
        print("   The list is empty - write new_deck() and run again.")
        check_part1()
        return

    print("\nWhat the list REALLY looks like (first 4 cards):")
    print("   " + str(deck[:4]) + " ...")
    print("   [ ] is the list.  ( ) is one card - a tuple.")

    card = deck[0]
    print("\nOne card:  " + str(card))
    print("   card[0] is the rank: " + repr(card[0]))
    print("   card[1] is the suit: " + repr(card[1]))

    print("\nThe whole deck IN ORDER - one suit per row:")
    show_rows(deck)

    shuffled = build_deck()
    print("\nbuild_deck() - the same cards, SHUFFLED (run again: it changes):")
    show_rows(shuffled)
    if len(shuffled) > 0:
        print("\nThe top of the deck is the END of the list: " + str(shuffled[-1]))
        print("   That is the card deck.pop() will deal first.")

    check_part1()


def demo_part2():
    heading("PART 2 - VALUE OF ONE CARD")
    print("A rank is TEXT, not a number:")
    print('   "7" + "3"           = ' + repr("7" + "3"))
    print('   int("7") + int("3") = ' + str(int("7") + int("3")))

    print("\nSome cards and what card_value() says they are worth:")
    for card in [("7", "clubs"), ("10", "hearts"), ("K", "spades"), ("Q", "hearts"), ("A", "diamonds")]:
        print("   " + str(card).ljust(20) + " rank " + repr(card[0]).ljust(5) + " -> " + str(card_value(card)))

    print("\nEvery rank:")
    row = []
    for rank in RANKS:
        row.append(rank + "=" + str(card_value((rank, "hearts"))))
    print("   " + "  ".join(row))

    total = 0
    for card in new_deck():
        total += card_value(card)
    print("\nAll 52 cards added up: " + str(total) + "   (should be 380)")

    check_part2()


def demo_part3():
    heading("PART 3 - VALUE OF A HAND (THE ACE RULE)")
    hands = [
        [("K", "hearts"), ("9", "clubs")],
        [("A", "hearts"), ("K", "clubs")],
        [("A", "hearts"), ("A", "clubs")],
        [("A", "hearts"), ("A", "clubs"), ("K", "spades")],
        [("K", "hearts"), ("Q", "clubs"), ("5", "spades")],
    ]
    print("   hand               plain sum   hand_value()")
    for hand in hands:
        plain = 0
        for card in hand:
            plain += card_value(card)
        labels = " ".join(short(c) for c in hand)
        print("   " + labels.ljust(18) + str(plain).rjust(9) + str(hand_value(hand)).rjust(15))
    print("   Where the two columns differ, an ace dropped from 11 to 1.")

    check_part3()


def demo_part4():
    heading("PART 4 - DEAL AND SHOW")
    deck = build_deck()
    if len(deck) == 0:
        print("   build_deck() is empty - finish Part 1 first.")
        return
    hand = []
    for _ in range(2):
        print("Deck has " + str(len(deck)) + " cards. Next off the top: " + str(deck[-1]))
        deal_card(deck, hand)
        print("   after deal_card -> deck has " + str(len(deck)) + ", hand is " + str(hand))
    print("\nshow_hand prints:")
    show_hand("You", hand)
    print("\nWith the second card hidden (the dealer's view):")
    show_hand("Dealer", hand, True)

    check_part4()


def demo_part5():
    heading("PART 5 - THE PLAYER'S TURN")
    deck = build_deck()
    if len(deck) == 0:
        print("   build_deck() is empty - finish Part 1 first.")
        return
    hand = [deck.pop(), deck.pop()]
    show_hand("You", hand)
    print("Try typing something that is not h or s first.")
    total = player_turn(deck, hand)
    print("\nplayer_turn returned " + str(total))


def demo_part6():
    heading("PART 6 - THE DEALER'S TURN")
    deck = build_deck()
    if len(deck) == 0:
        print("   build_deck() is empty - finish Part 1 first.")
        return
    hand = [("2", "clubs"), ("3", "hearts")]
    print("The dealer starts on a low hand, so it has to hit:")
    show_hand("Dealer", hand)
    total = dealer_turn(deck, hand)
    print("dealer_turn returned " + str(total))

    check_part6()


def demo_part7():
    heading("PART 7 - WHO WON?")
    print("   player  dealer   result")
    for p, d in [(20, 18), (17, 19), (18, 18), (22, 17), (19, 25), (22, 23)]:
        print("   " + str(p).rjust(6) + str(d).rjust(8) + "   " + decide_winner(p, d))

    check_part7()


def demo_part8():
    heading("PART 8 - CHIPS AND BETTING")
    chips = 100
    print("Try typing a word, then 0, then a number over " + str(chips) + " first.")
    bet = get_bet(chips)
    print("\nget_bet returned " + str(bet))
    print("If you win, you have " + str(chips + bet) + " chips.")
    print("If you lose, you have " + str(chips - bet) + " chips.")


def demo_part9():
    heading("PART 9 - NATURAL BLACKJACK")
    hands = [
        [("A", "hearts"), ("K", "clubs")],
        [("10", "hearts"), ("J", "clubs")],
        [("7", "hearts"), ("7", "clubs"), ("7", "spades")],
    ]
    for hand in hands:
        labels = " ".join(short(c) for c in hand)
        print("   " + labels.ljust(12) + " total " + str(hand_value(hand)).rjust(2)
              + "   is_blackjack -> " + str(is_blackjack(hand)))

    check_part9()


def play_game():
    heading("CHECKING EVERY PART BEFORE THE GAME")
    passed = [check_part1(), check_part2(), check_part3(), check_part4(),
              check_part6(), check_part7(), check_part9()]
    if not all(passed):
        print("\nFix the FAIL lines above first - then the game will start.")
        return
    print()
    main()


if __name__ == "__main__":
    if PART == 1:
        demo_part1()
    elif PART == 2:
        demo_part2()
    elif PART == 3:
        demo_part3()
    elif PART == 4:
        demo_part4()
    elif PART == 5:
        demo_part5()
    elif PART == 6:
        demo_part6()
    elif PART == 7:
        demo_part7()
    elif PART == 8:
        demo_part8()
    elif PART == 9:
        demo_part9()
    elif PART == 10 or PART == "game":
        play_game()
    else:
        print('PART must be 1-10 or "game"')
