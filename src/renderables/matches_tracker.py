import os
import redis
from datetime import datetime
from rgbmatrix import graphics
from utils import parse_color, load_font
from renderables.base import Renderable

class MatchesTracker(Renderable):
    def __init__(self):
        self.x = 10
        self.y = 7 + 10

        self.color = parse_color('#FFFFFF')  # White color for the text
        self.font = load_font(os.path.join("src", "assets", "fonts", "6x10.bdf"))
        self.redis = redis.Redis(host='192.168.1.139', port=6379, decode_responses=True)
        self.dataM = {}
        self.dataP = {}
        self.error = "Initializing..."
        self.update_interval = 30
        self.last_update = datetime.now()
        self.reloadData()

    def reloadData(self):
        # Aquí puedes agregar la lógica para recargar los datos
        self.cached_text = "Updated text"

        clusters = ["europe", "americas", "asia", "sea"]

        try:
            for cluster in clusters:
                self.dataM[cluster] = self.redis.hget(f"aggregation-progress:match-id-only:{cluster}", "percentageCompleted")
            self.error = None
        except Exception as e:
            self.error = "Error Redis"
            print(f"Error connecting to Redis: {e}")

        try:
            for cluster in clusters:
                self.dataP[cluster] = self.redis.hget(f"aggregation-progress:participants-only:{cluster}", "percentageCompleted")
            self.error = None
        except Exception as e:
            self.error = "Error Redis"
            print(f"Error connecting to Redis: {e}")

    def render(self, canvas, timestamp):
        current_time = datetime.now()
        if (current_time - self.last_update).total_seconds() >= self.update_interval:
            self.reloadData()
            self.last_update = current_time

        if self.error:
            graphics.DrawText(canvas, self.font, self.x, self.y, self.color, self.error)
        else:
            y_separation = 10
            for i, (cluster, percentage) in enumerate(self.dataM.items()):
                clusterString = cluster.upper().ljust(10, " ")
                if percentage is not None:
                    text = f"{clusterString}: {percentage}%"
                else:
                    text = f"{clusterString}: No data"
                graphics.DrawText(canvas, self.font, self.x, self.y + i * y_separation, self.color, text)
            for i, (cluster, percentage) in enumerate(self.dataP.items()):
                clusterString = cluster.upper().ljust(10, " ")
                if percentage is not None:
                    text = f"{clusterString}: {percentage}%"
                else:
                    text = f"{clusterString}: No data"
                graphics.DrawText(canvas, self.font, self.x, self.y + i * y_separation + 50, self.color, text)


