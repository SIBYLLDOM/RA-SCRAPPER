import sys

def show_progress(percent, width=10):
    filled = int(width * percent / 100)
    bar = "█" * filled + "░" * (width - filled)
    sys.stdout.write(f"\rOverall Progress: {bar} {percent}%")
    sys.stdout.flush()

def complete():
    print()  # move to next line
