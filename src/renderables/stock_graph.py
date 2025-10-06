import os
from PIL import Image
from rgbmatrix import graphics
from renderables.base import Renderable
import yfinance as yf
from utils import load_font, get_color
from datetime import datetime

brightness = 32

red_color = get_color(graphics.Color(255, 0, 0), brightness)
green_color = get_color(graphics.Color(0, 255, 0), brightness)
gray_color = get_color(graphics.Color(255, 255, 255), brightness)

class StockGraphElement(Renderable):
    def __init__(self, x=0, y=0, symbol="TSLA"):
      self.update_interval = 300
      self.last_update = datetime.now()

      self.x = x
      self.y = y + 7
      self.symbol = symbol
      self.low = 0
      self.high = 0
      self.prev_close = 0
      self.current_price = 0

      self.diff = 0
      self.diffPercent = 0

      self.color = green_color

      self.font = load_font(os.path.join("src", "assets", "fonts", "6x10.bdf"))
      self.reloadData()

    def reloadData(self):
      ticker = yf.Ticker(self.symbol)
      data = ticker.info

      self.prev_close = data["regularMarketPreviousClose"]
      self.current_price = data["regularMarketPrice"]
      self.low = data["dayLow"]
      self.high = data["dayHigh"]

      self.diff = self.current_price - self.prev_close
      self.diffPercent = (self.diff / self.prev_close) * 100 if self.prev_close != 0 else 0
      self.color = green_color if self.diff >= 0 else red_color

      print(f"StockGraphElement: {self.symbol} prev_close: {self.prev_close} current_price: {self.current_price} low: {self.low} high: {self.high} diff: {self.diff}")
      pass

    def render(self, canvas, timestamp):
      current_time = datetime.now()
      if (current_time - self.last_update).total_seconds() >= self.update_interval:
          self.reloadData()
          self.last_update = current_time

      graphics.DrawText(canvas, self.font, self.x, self.y, gray_color, f"{self.symbol}")
      graphics.DrawText(canvas, self.font, self.x, self.y + 8, gray_color, f"{self.current_price:.2f}%")
      graphics.DrawText(canvas, self.font, self.x + 50, self.y + 8, self.color, f"{self.diffPercent:+.2f}%")