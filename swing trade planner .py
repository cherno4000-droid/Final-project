import os
from datetime import date

FILENAME = "trades.txt"   # the journal file; one trade per line


def money(amount):
    """Format dollars so a loss shows as -$50.00 instead of $-50.00."""
    if amount < 0:
        return f"-${-amount:.2f}"
    return f"${amount:.2f}"


# ---------- input helpers (keep asking until the answer is valid) ----------

def getNumber(prompt, minimum=0, maximum=None):
    """Ask until the user types a number greater than minimum (and at most maximum)."""
    while True:
        text = input(prompt).strip()
        try:
            value = float(text)
        except ValueError:
            print("Please enter a number, like 25.50")
            continue
        if value <= minimum:
            print("The number must be greater than", minimum)
            continue
        if maximum is not None and value > maximum:
            print("The number can't be more than", maximum)
            continue
        return value


def getAnyNumber(prompt):
    """Ask until the user types a number. Negative numbers are allowed (MACD can be negative)."""
    while True:
        text = input(prompt).strip()
        try:
            return float(text)
        except ValueError:
            print("Please enter a number, like 1.25 or -0.8")


def getWholeNumber(prompt):
    """Ask until the user types a whole number greater than 0."""
    while True:
        text = input(prompt).strip()
        if text.isdigit() and int(text) > 0:
            return int(text)
        print("Please enter a whole number, like 50")


# ---------- 1. plan a trade ----------

def calcPositionSize(account, riskPercent, entry, stop):
    """Shares to buy so that hitting the stop loses only riskPercent of the account."""
    riskAmount = account * riskPercent / 100      # dollars I'm willing to lose
    riskPerShare = entry - stop                   # dollars lost per share if stopped out
    shares = int(riskAmount / riskPerShare)       # whole shares only
    return shares, riskAmount, riskPerShare


def rewardToRisk(entry, stop, target):
    """How many dollars I can make for every dollar I risk."""
    return (target - entry) / (entry - stop)


def planTrade():
    print("\n--- Plan a trade (long trades) ---")
    account = getNumber("Account size ($): ")
    riskPercent = getNumber("Percent of account to risk on this trade (example 1): ", 0, 100)
    entry = getNumber("Entry price: ")

    stop = getNumber("Stop-loss price (must be below entry): ")
    while stop >= entry:
        print("For a long trade the stop has to be below the entry price.")
        stop = getNumber("Stop-loss price (must be below entry): ")

    target = getNumber("Target price (must be above entry): ")
    while target <= entry:
        print("For a long trade the target has to be above the entry price.")
        target = getNumber("Target price (must be above entry): ")

    shares, riskAmount, riskPerShare = calcPositionSize(account, riskPercent, entry, stop)

    # can't buy more shares than the account can pay for
    maxAffordable = int(account / entry)
    if shares > maxAffordable:
        shares = maxAffordable
        print("Note: your account can't afford the full size, so shares were capped.")

    if shares == 0:
        print("\nYour risk amount is too small for even 1 share at that stop distance.")
        return

    ratio = rewardToRisk(entry, stop, target)
    print("\nResults")
    print("-------")
    print(f"Shares to buy:        {shares}")
    print(f"Position cost:        ${shares * entry:.2f}")
    print(f"Money at risk:        ${shares * riskPerShare:.2f}")
    print(f"Money if target hit:  ${shares * (target - entry):.2f}")
    print(f"Reward-to-risk:       {ratio:.2f} to 1")

    if ratio < 2:
        print("Heads up: many swing traders look for at least 2 to 1.")
    if riskPercent > 2:
        print("Heads up: risking more than 2% of your account on one trade is aggressive.")


# ---------- 2. log a finished trade ----------

def logTrade():
    print("\n--- Log a finished trade ---")
    symbol = input("Ticker symbol (example AAPL): ").strip().upper()
    while symbol == "" or "," in symbol:
        print("Please enter a ticker with no commas.")
        symbol = input("Ticker symbol (example AAPL): ").strip().upper()

    entry = getNumber("Price you bought at: ")
    exitPrice = getNumber("Price you sold at: ")
    shares = getWholeNumber("Number of shares: ")

    profit = (exitPrice - entry) * shares
    line = f"{date.today()},{symbol},{entry},{exitPrice},{shares},{profit:.2f}\n"

    with open(FILENAME, "a") as file:      # "a" adds to the end instead of erasing the file
        file.write(line)

    print("Saved. Profit/loss on this trade:", money(profit))


# ---------- 3. read the journal back and show stats ----------

def loadTrades():
    trades = []
    if not os.path.exists(FILENAME):
        return trades

    with open(FILENAME, "r") as file:
        for line in file:
            fields = line.strip().split(",")
            if len(fields) != 6:
                continue                   # skip blank or damaged lines
            try:
                trade = {
                    "date": fields[0],
                    "symbol": fields[1],
                    "entry": float(fields[2]),
                    "exit": float(fields[3]),
                    "shares": int(fields[4]),
                    "profit": float(fields[5]),
                }
            except ValueError:
                continue
            trades.append(trade)
    return trades


def showJournal():
    trades = loadTrades()
    print("\n--- Trade journal ---")
    if len(trades) == 0:
        print("No trades saved yet. Use option 2 to log one.")
        return

    print(f"{'Date':<12}{'Ticker':<8}{'Buy':>9}{'Sell':>9}{'Shares':>8}{'Profit':>11}")
    total = 0.0
    wins = 0
    losses = 0
    winTotal = 0.0
    lossTotal = 0.0
    best = trades[0]
    worst = trades[0]

    for trade in trades:
        print(f"{trade['date']:<12}{trade['symbol']:<8}{trade['entry']:>9.2f}"
              f"{trade['exit']:>9.2f}{trade['shares']:>8}{trade['profit']:>11.2f}")
        profit = trade["profit"]
        total += profit
        if profit > 0:
            wins += 1
            winTotal += profit
        else:
            losses += 1
            lossTotal += profit
        if profit > best["profit"]:
            best = trade
        if profit < worst["profit"]:
            worst = trade

    count = len(trades)
    print("\nStats")
    print("-----")
    print(f"Trades:           {count}")
    print(f"Win rate:         {wins / count * 100:.1f}%  ({wins} wins, {losses} losses)")
    print(f"Total profit:     {money(total)}")
    print(f"Average profit:   {money(total / count)} per trade")
    if wins > 0:
        print(f"Average win:      {money(winTotal / wins)}")
    if losses > 0:
        print(f"Average loss:     {money(lossTotal / losses)}")
    print(f"Best trade:       {best['symbol']} ({money(best['profit'])})")
    print(f"Worst trade:      {worst['symbol']} ({money(worst['profit'])})")


# ---------- 4. trend check (numbers you read off a chart) ----------

def trendCheck():
    print("\n--- Trend check ---")
    print("Type in these numbers from a chart of the stock:")
    price = getNumber("Latest closing price: ")
    sma20 = getNumber("20-day moving average: ")
    sma50 = getNumber("50-day moving average: ")
    macd = getAnyNumber("MACD line value: ")
    signal = getAnyNumber("MACD signal line value: ")

    print("\nResults")
    print("-------")

    # trend: compare the price to the 20-day average, and the 20-day to the 50-day
    if price > sma20 and sma20 > sma50:
        print("Trend: UPTREND (price above the 20-day, which is above the 50-day)")
        direction = "up"
    elif price < sma20 and sma20 < sma50:
        print("Trend: DOWNTREND (price below the 20-day, which is below the 50-day)")
        direction = "down"
    else:
        print("Trend: MIXED / SIDEWAYS (no clear trend)")
        direction = "mixed"

    # momentum: MACD above its signal line is bullish, below is bearish
    if macd > signal:
        print("MACD: above its signal line (bullish momentum)")
        bullish = True
    else:
        print("MACD: at or below its signal line (bearish momentum)")
        bullish = False

    if direction == "up" and bullish:
        print("\nThe trend and MACD agree: conditions look favorable for a long swing trade.")
    elif direction == "down" and not bullish:
        print("\nBoth point down, so a long swing trade would be going against the trend.")
    else:
        print("\nThe trend and MACD don't agree, so a long trade is less convincing.")


# ---------- menu ----------

def main():
    print("SWING TRADE PLANNER AND JOURNAL")
    print("For practice and learning only. This is not financial advice.")

    while True:
        print("\nMenu")
        print("1. Plan a trade (position size and reward-to-risk)")
        print("2. Log a finished trade")
        print("3. View journal and stats")
        print("4. Trend check (moving averages and MACD)")
        print("5. Quit")
        choice = input("Choose 1-5: ").strip()

        if choice == "1":
            planTrade()
        elif choice == "2":
            logTrade()
        elif choice == "3":
            showJournal()
        elif choice == "4":
            trendCheck()
        elif choice == "5":
            print("Goodbye, and manage your risk.")
            break
        else:
            print("Please type a number from 1 to 5.")


main()
