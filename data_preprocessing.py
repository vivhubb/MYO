import csv
from pathlib import Path
import numpy as np


# ====================== VARIABLES ======================
# session files
session_files = [
    "data/sessions/training/v_session_01.csv",
    "data/sessions/training/v_session_02.csv",
    "data/sessions/training/v_session_03.csv",
    "data/sessions/training/v_session_04.csv",
    "data/sessions/training/vivienne_session_01.csv",
    "data/sessions/training/vivienne_session_02.csv",
    "data/sessions/training/vivienne_session_03.csv",
    "data/sessions/training/vivienne_session_04.csv",
    "data/sessions/training/vivienne_session_05.csv",
    "data/sessions/training/vivienne_session_06.csv",
    "data/sessions/training/vivienne_session_07.csv",
    "data/sessions/training/vivienne_session_08.csv"
]

# combined csv headers
combined_headers = ["timestamp","name","session","label","phase","repetition","fatigue",
           "ch_01","ch_02","ch_03","ch_04","ch_05","ch_06","ch_07","ch_08"]

# feature csv headers
features_headers = ["name", "session", "label", "repetition", 
                    "01_mav", "02_mav", "03_mav", "04_mav", "05_mav", "06_mav", "07_mav", "08_mav", 
                    "01_rms", "02_rms", "03_rms", "04_rms", "05_rms", "06_rms", "07_rms", "08_rms"]

# path to combined csv
combined_path = Path("data/combined_data.csv")
# path to non-overlapping csv
nsw_path = Path("data/feature_nsw.csv")
# path to overlapping csv
osw_path = Path("data/feature_osw.csv")


# ====================== COMBINE CSV ======================
# function to combine and clean CSV session files
def combine_cleaned_csv():
    # create combined csv file
    with open (combined_path, "w", newline="") as csvfile:
        csv_writer = csv.writer(csvfile)
        # write the headers into the csv file
        csv_writer.writerow(combined_headers)

        # open each session file
        for session in session_files:
            with open(session, newline="") as sessionfile:
                # Dictreader looks up each value by its column name
                reader = csv.DictReader(sessionfile)

                # skip rows where "phase" = "moving" or "label" = "neutral"
                for row in reader:
                    if row["phase"].strip() == "moving":
                        continue
                    if row["label"].strip() == "neutral":
                        continue

                    # write row
                    csv_writer.writerow([row[column] for column in combined_headers])


# ====================== FEATURE CSV ======================
# function to write headers into feature CSV files
def create_feature_csv(filepath):
    with open(filepath, "w", newline="") as nswfile:
        csv_writer = csv.writer(nswfile)
        # write headers into the csv file
        csv_writer.writerow(features_headers)


# ====================== GROUP DATA ======================
# function to group combined data samples by name, session, label, and repetition
def group_samples():
    group_details = ["name", "session", "label", "repetition"]
    channels = ["ch_01","ch_02","ch_03","ch_04","ch_05","ch_06","ch_07","ch_08"]

    groups = []
    previous_details = None

    with open(combined_path, newline="") as combinedcsv:
        reader = csv.DictReader(combinedcsv)

        for row in reader:
            # get name, session, lable, and repetition for this row
            details = [row[column] for column in group_details]

            # start a new group when any of the details change
            if details != previous_details:
                samples = []     # holds all collected rows
                groups.append((details, samples))
                previous_details = details

                # get the 8 channel readings for this row
                sample = []     # holds 1 row
                for channel in channels:
                    value = float(row[channel])
                    sample.append(value)

                # add sample to the group
                samples.append(sample)

    return groups


# ====================== SLIDING WINDOWS ======================
# non-overlapping sliding window
def nsw_window(samples):
    nsw_window_length = 40
    nsw_window = []
    nsw_windows = []

    for sample in samples:
        # add samples to the sliding window
        nsw_window.append(sample)

        # if window has 40 samples
        if len(nsw_window) == nsw_window_length:
            # add completed window to the windows list
            nsw_windows.append(nsw_window)
            # clear window for the next 40 samples (no overlap)
            nsw_window = []

    return nsw_windows

# overlapping sliding window
def osw_window(samples):
    osw_window_length = 40
    osw_overlap = 20
    osw_window = []
    osw_windows = []
    
    for sample in samples:
        # add samples to the sliding window
        osw_window.append(sample)
    
        # if window has 40 samples
        if len(osw_window) == osw_window_length:
            # add completed window to the windows list
            osw_windows.append(osw_window)
            # clear half the window (50% overlap)
            osw_window = osw_window[osw_overlap:]
    
    return osw_windows


# ====================== HELPER FUNCTION ======================
# function to get all values for one channel
def get_channel_values(window, channel):
    channel_values = []
    for sample in window:
        # collect values and add to channel_values list
        channel_values.append(sample[channel])
    # convert to NumPy array
    np_channel_values = np.array(channel_values)

    return np_channel_values


# ====================== CALCULATION FUNCTIONS ======================
# function to calculate Mean Absolute Value (MAV)
def calculate_mav(window):
    mav_results = []

    # for all channels (8)
    for channel in range(8):
        np_channel_values = get_channel_values(window, channel)
        # calculate MAV and add values to mav_results list
        mav_results.append(np.mean(abs(np_channel_values)))

    return mav_results

# function to calculate Root Mean Square (RMS)
def calculate_rms(window):
    rms_results = []

    # for all channels (8)
    for channel in range(8):
        np_channel_values = get_channel_values(window, channel)
        # calculate RMS and add values to rem_results list
        rms_results.append(np.sqrt(np.mean(np_channel_values**2)))

    return rms_results


# ====================== MAIN ======================
def main():
    # combine and clean session csv files
    combine_cleaned_csv()
    # create csv file for non-overlapping sliding window features
    create_feature_csv(nsw_path)
    # create csv file for overlapping sliding window features
    create_feature_csv(osw_path)


if __name__ == "__main__":
    main()
