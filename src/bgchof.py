"""A python module to calculate a fasting diet.

Logic
the user asks for a particular date/week/month/year
- check if there is a file, matching the requested year
- if not, generate the full list for the year and write it down
- load the file and get the value for the requested period
- load the (localized) text strings matching the value(s)
- bassed on the request, form the output

"""
import sys
import warnings
from datetime import date

# set sys.path
# sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from fasting_io import read_fasting_list, write_fasting_list, clear_cache
from fasting_status import fasting_value_to_message

# from calculateEasterSunday import calcEaster
from generateCalendar import date_number, fastingYearList

# from src.calculateEasterSunday import calcEaster

def _get_fasting_list_for_year(year: int) -> list[int]:
    """Load or generate the fasting calendar for a year.

    Args:
        year: The calendar year to load.

    Returns:
        The daily fasting status values for the year.
    """
     # check if we have the list structure pre-populated
    my_fasting_list = read_fasting_list(year)
    if my_fasting_list is None:  # we found no file, we need to generate a list
        my_fasting_list = fastingYearList(year)
        # make sure we serialize the calendar, so it can be re-used in the future
        write_fasting_list(year, my_fasting_list)
    return my_fasting_list


def get_fasting_message_for_date(input_date: date):
    """Calculate the fasting status and forms a text message for a particular date.

    Args:
        input_date: a date for which to calculate the status

    Returns:
        An text string, describing the fasting do's and don'ts

    """
    #use the internal function to load the list for the input_date.year
    my_fasting_list = _get_fasting_list_for_year(input_date.year)
    return fasting_value_to_message(int(my_fasting_list[date_number
    (input_date) -1]))


def get_status_for_date(input_date: date):
    """Calculate the fasting status for a particular date.

    Args:
        input_date: a date for which to calculate the status

    Returns:
        An integer (0..6) representing the fasting status

    """
    my_fasting_list = _get_fasting_list_for_year(input_date.year)
    return int(my_fasting_list[date_number(input_date) - 1])

def getStatusForDate(input_date: date):
    """
    Keep for compatibility
    """
    warnings.warn("getStatusForDate is being deprecated, pls use get_status_for_date().", stacklevel=2)
    return get_status_for_date(input_date)

def getFastingMessageForDate(input_date: date):
    """
    Keep for compatibility
    """
    warnings.warn("getFastingMessageForDate is being deprecated, pls use get_fasting_message_for_date().", stacklevel=2)
    return get_fasting_message_for_date(input_date)



def main(argv=None) -> int:
    """Evaluate the CLI arguments and calculate the fasting status.

    Args:
        argv: Command-line arguments including the program name. Defaults to
            ``sys.argv`` when omitted. Supply a date in YYYY-MM-DD format,
            omit the date for today, or use ``--clear-cache YEAR`` to clear
            the cache for a given year.

    Returns:
        Exit status code: 0 on success, 1 on usage or runtime error.

    """
    if argv is None:
        argv = sys.argv

    # Check for cache clearing command
    if len(argv) == 3 and argv[1] == "--clear-cache":
        try:
            year = int(argv[2])

            # Check if cache file exists and get its path
            from fasting_io import BGCHOF_CFG_CFG_DATAFILE_PREFIX

            cache_file = BGCHOF_CFG_CFG_DATAFILE_PREFIX / f"{year}.csv"

            if not cache_file.exists():
                print(f"No cache file found for year {year}")
                return 0

            # Ask for confirmation
            response = input(f"Are you sure you want to delete {cache_file}? (y/N): ")
            if response.lower() != "y":
                print("Operation cancelled")
                return 0

            # Attempt to clear the cache
            result = clear_cache(year)
            if result:
                print(f"Successfully cleared cache for year {year}")
                return 0
            print(f"Failed to clear cache for year {year}")
            return 1

        except ValueError:
            sys.stderr.write("Error: Year must be a valid integer\n")
            return 1
        except PermissionError as e:
            sys.stderr.write(f"Permission denied: Cannot delete cache file. {e}\n")
            return 1
        except OSError as e:
            sys.stderr.write(f"Error clearing cache: {e}\n")
            return 1

    # check for number of arguments - should be one (year) plus one (name of program itself)
    if (len(argv) > 2) or (len(argv) < 1):
        sys.stderr.write("USAGE: python /path/to/bgchof.py [date|--clear-cache YEAR]\n")
        sys.stderr.write("  date: YYYY-MM-DD format (optional, defaults to today)\n")
        sys.stderr.write("  --clear-cache YEAR: clear cache for specified year\n")
        return 1
    elif len(argv) == 1:
        # print("NoThe argument should be an day in the format yyyy-mm-dd)
        # return None
        d_input_date = date.today()
    else:
        s_input_date = argv[1]
        # check for valid type
        try:
            d_input_date = date.fromisoformat(s_input_date)
        except ValueError:
            sys.stderr.write("The argument should be an day in the format yyyy-mm-dd\n")
            return 1

    # get the status
    print(get_fasting_message_for_date(d_input_date))
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))


# debug

# myDate = date.today()
# myDate = date(2024, 11, 11)
# status = getFastingStatusForDate(myDate)
# print(status)
