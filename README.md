# Swing Trade Planner and Journal
=


By cherno BARRY prefered NAME :  Barry  Freshman at Temple University
heres a walkthrough vidieo me demonstrading my program 
https://youtube.com/shorts/TYHp0smUtz4?feature=share
## What it does

A console program for swing traders. It plans a trade before you take it, logs the result afterward, and shows your stats.

1. **Plan a trade:** enter account size, percent to risk, entry, stop and target. It tells you how many shares to buy, how much you risk, how much you make if the target hits, and the reward-to-risk ratio.
2. **Log a finished trade:** saves the date, ticker, buy price, sell price, shares and profit to `trades.txt`.
3. **View journal and stats:** shows every trade in a table with win rate, total profit, average win, average loss, and best and worst trade.
4. **Trend check:** enter the closing price, 20-day and 50-day moving averages, and the MACD and signal values. It tells you if the trend and momentum support a long trade.

For practice and learning only. This is not financial advice.

## How to run it

1. Download `swing_planner.py`.
2. Open it in IDLE and press F5, or run `python3 swing_planner.py` in Terminal.
3. Pick an option from the menu (1 to 5).

]
## Example

Account $10,000, risk 1%, entry $50, stop $48, target $56:

- Shares to buy: 50
- Money at risk: $100.00
- Money if target hit: $300.00
- Reward-to-risk: 3.00 to 1

## Python concepts used

Functions, while loops with try/except input checking, if/elif menus, f-strings, lists and dictionaries, file reading and appending.

## Challenges I faced and overcame

The hardest part was adding MACD to the program. Calculating it from raw price data would have been too complicated, so I changed the trend check to take the numbers from a chart: the closing price, the 20-day and 50-day moving averages, and the MACD and signal values. The program compares them. If MACD is above its signal line, momentum is bullish. If the price is above the 20-day average and the 20-day is above the 50-day, it is an uptrend. When both agree, it says conditions look favorable.

The other challenge was making sure losing trades show up correctly. A loss has to display as a negative number, such as -$126.00, and it has to count in the win rate, the average loss and the worst trade. I tested it with a winning trade and a losing trade to make sure the journal reported both.

## What I learned

I learned how to break a program into functions, check user input with try/except so it keeps asking until the input is valid, and save data to a file and read it back. I also learned how position sizing and reward-to-risk are calculated.

## What I enjoyed

I enjoyed building something I will actually use. I plan to keep logging my own trades so I can track my win rate over time.
