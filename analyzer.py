def analyze_log(file_name):
    error_count = 0
    warning_count = 0

    with open(file_name, "r") as file:
        lines = file.readlines()

    for line in lines:
        if "ERROR" in line:
            error_count += 1
        elif "WARNING" in line:
            warning_count += 1

    print("\nAnalysis Complete")
    print("------------------")
    print(f"Errors: {error_count}")
    print(f"Warnings: {warning_count}")

    with open("report.txt", "w") as report:
        report.write("Log Analysis Report\n")
        report.write("------------------\n")
        report.write(f"Errors: {error_count}\n")
        report.write(f"Warnings: {warning_count}\n")

    print("Report saved to report.txt")


file_name = input("Enter log file name: ")
analyze_log(file_name)