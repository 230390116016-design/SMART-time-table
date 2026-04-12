from datetime import datetime

def detect_conflict(events, new_start, new_end):

    # Convert new input to datetime (naive)
    new_start = datetime.fromisoformat(new_start.strip())
    new_end = datetime.fromisoformat(new_end.strip())

    for event in events:

        start_str = event['start'].get('dateTime', event['start'].get('date'))
        end_str = event['end'].get('dateTime', event['end'].get('date'))

        # 🔥 Remove timezone if present
        if "+" in start_str:
            start_str = start_str.split("+")[0]
        if "+" in end_str:
            end_str = end_str.split("+")[0]

        start = datetime.fromisoformat(start_str)
        end = datetime.fromisoformat(end_str)

        if new_start < end and new_end > start:
            return True

    return False