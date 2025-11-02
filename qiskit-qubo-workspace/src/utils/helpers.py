def format_data(data):
    # Function to format data for output
    return str(data)

def log_message(message):
    # Function to log messages to the console
    print(f"[LOG] {message}")

def validate_input(input_data):
    # Function to validate input data
    if not input_data:
        raise ValueError("Input data cannot be empty.")
    return True

def save_results(results, filename):
    # Function to save results to a file
    with open(filename, 'w') as f:
        f.write(str(results))