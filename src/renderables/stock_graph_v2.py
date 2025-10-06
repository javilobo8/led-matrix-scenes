import os
from rgbmatrix import graphics
from renderables.base import Renderable
import yfinance as yf
from utils import load_font, get_color
from datetime import datetime

brightness = 128

red_color = get_color(graphics.Color(255, 0, 0), brightness)
green_color = get_color(graphics.Color(0, 255, 0), brightness)
gray_color = get_color(graphics.Color(128, 128, 128), brightness)
white_color = get_color(graphics.Color(255, 255, 255), brightness)

def get_symbol_data(symbol: str):
  ticker = yf.Ticker(symbol)
  data = ticker.info

  prev_close = data["regularMarketPreviousClose"]
  current_price = data["regularMarketPrice"]
  low = data["dayLow"]
  high = data["dayHigh"]
  name = data["shortName"]

  diff = current_price - prev_close
  diff_percent = (diff / prev_close) * 100 if prev_close != 0 else 0
  color = green_color if diff >= 0 else red_color

  print(f"get_symbol_data: {symbol} prev_close: {prev_close} current_price: {current_price} low: {low} high: {high} diff: {diff}")

  return symbol, low, high, prev_close, current_price, diff, diff_percent, color, name

class StockGraphV2Element(Renderable):
    def __init__(self, x=0, y=0, symbols: list = ["TSLA"]):
      self.update_interval = 300
      self.last_update = datetime.now()

      self.x = x + 2
      self.y = y + 9

      self.y_spacing = 20
      self.symbols = symbols

      self.symbol_data: dict[str, dict] = {}

      self.font = load_font(os.path.join("src", "assets", "fonts", "6x10.bdf"))
      self.reloadData()

    def reloadData(self):
      for symbol in self.symbols:
          symbol, low, high, prev_close, current_price, diff, diff_percent, color, name = get_symbol_data(symbol)
          self.symbol_data[symbol] = {
              "low": low,
              "high": high,
              "prev_close": prev_close,
              "current_price": current_price,
              "diff": diff,
              "diff_percent": diff_percent,
              "color": color,
              "name": name
          }
      pass

    def render(self, canvas, timestamp):
      current_time = datetime.now()
      if (current_time - self.last_update).total_seconds() >= self.update_interval:
          self.reloadData()
          self.last_update = current_time

      for i, symbol in enumerate(self.symbols):
          data = self.symbol_data.get(symbol)
          if data:
              y_offset = i * self.y_spacing + self.y

              graphics.DrawText(canvas, self.font, self.x, y_offset, white_color, f"{str(symbol).ljust(4, ' ')} - {data['name'][:10]}")
              graphics.DrawText(canvas, self.font, self.x, y_offset + 9, gray_color, f"{data['current_price']:.2f}")
              graphics.DrawText(canvas, self.font, self.x - 1, y_offset + 9, data["color"], f"{data['diff_percent']:+.2f}".rjust(21, ' '))

              graphics.DrawLine(canvas, 0, self.y_spacing * i, 127, self.y_spacing * i, gray_color)
              if i == len(self.symbols) - 1:
                  last_y = self.y_spacing * (i + 1)
                  graphics.DrawLine(canvas, 0, last_y, 127, last_y, gray_color)
                  graphics.DrawLine(canvas, 0, last_y, 0, 0, gray_color) # Left line
                  graphics.DrawLine(canvas, 127, 0, 127, last_y, gray_color) # Right line