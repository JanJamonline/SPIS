from predictive_layer.state_history_recorder import StateHistoryRecorder
from datetime import datetime, timedelta

recorder = StateHistoryRecorder(symbol="SOL")

end_date = datetime.utcnow()
start_date = end_date - timedelta(days=720)

recorder.build_dataset(
    start_date=start_date.strftime("%Y-%m-%d"),
    end_date=end_date.strftime("%Y-%m-%d")
)
