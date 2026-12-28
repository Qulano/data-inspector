from rich import print
from rich.panel import Panel
import sys
from contextlib import nullcontext


def read_dataset(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            list_with_words = line.strip().split(",")
            yield list_with_words

def inspector(dataset, output_path=None):
    try:
        header = next(dataset)
    except StopIteration:
        print('[bold red]File is empty[/bold red]')
        return False
    expected_count = len(header)
    if expected_count != 4:
        print('[bold red]File columns not equal to 4[/bold red]')
        return False
    out_file = None
    if output_path:
        out_file = open(output_path, 'w', encoding='utf-8')
    else:
        out_file = nullcontext()
    with out_file as open_out_file:
        if open_out_file is not None:
            open_out_file.write(",".join(header) + "\n")
        errors_count = 0
        seen_ids = set()
        rows_count = 0
        broken_counts = 0
        for index, row in enumerate(dataset, start=1):
            row_has_error = False
            if len(row) != expected_count:
                print(f"[bold red][Row {index}] Schema Error: expected {expected_count} columns, got {len(row)}![/bold red]\n")
                errors_count += 1
                row_has_error = True
            else:
                email = row[3]
                name = row[1]
                age = row[2]
                for char in name:
                    if char.isdigit():
                        print(f"[bold red][Row {index}] Name Error: digits found in name '{name}'![/bold red]\n")
                        errors_count += 1
                        row_has_error = True
                        break
                if "@" not in email or "." not in email:
                    print(f"[bold red][Row {index}] Email Error: invalid format '{email}'![/bold red]\n")
                    errors_count += 1
                    row_has_error = True
                for position in age:
                    if not position.isdigit():
                        print(f"[bold red][Row {index}] Age Error: non-numeric characters in age '{age}'![/bold red]\n")
                        errors_count += 1
                        row_has_error = True
                        break
                if "" in row:
                    print(f"[bold red][Row {index}] Null Value: empty field detected![/bold red]\n")
                    errors_count += 1
                    row_has_error = True
                if row[0] in seen_ids:
                    print(f"[bold red][Row {index}] Duplicate Error: duplicate Primary ID '{row[0]}'! [/bold red]\n")
                    errors_count += 1
                    row_has_error = True
                elif row[0]:
                    seen_ids.add(row[0])
            if row_has_error:
                broken_counts += 1
            rows_count += 1
            if not row_has_error and open_out_file is not None:
                open_out_file.write(",".join(row) + "\n")
            

    clean_rows_count = rows_count - broken_counts
    if rows_count == 0:
        print('[bold red]No data in the file[/bold red]')
        return False
    purity_rate = (clean_rows_count / rows_count) * 100    
    if errors_count == 0:
        status = "[bold green]DATASET VERIFIED [OK][/bold green]"
        box_color = "green"
    else:
        status = "[bold red]REQUIRES CLEANING [!][/bold red]"
        box_color = "red"
    text_panel = (f'''
[dim]Total rows checked:[/dim]     {rows_count}
[dim]Defects found:[/dim]          {errors_count}
[dim]Data Purity:[/dim]            {purity_rate:.1f}%
[dim]Status:[/dim]                 {status}''')
    print(Panel(text_panel, title ="[bold yellow]DIAGNOSTIC REPORT[/bold yellow]", border_style = box_color, expand = False))
    return True
        
if __name__ == "__main__":        
    try:
        if len(sys.argv) < 2:
            print(f'''[bold red]Error: Please provide path to CSV file![/bold red]
    [dim]Example: py inspector.py dirty_data.csv[/dim]''')
            sys.exit()
        else:
            file_path = sys.argv[1]
            data = read_dataset(file_path)
            if "--clean" in sys.argv:
                clean_file_path = "clean_data.csv"
                result = inspector(data, clean_file_path)
                if result:
                    print(f"[green]Dataset successfully sanitized and saved to '{clean_file_path}'![/green]")
            else:
                inspector(data)
    except FileNotFoundError:
        print(f"[bold red]Error: File '{file_path}' not found on disk![/bold red]")


        