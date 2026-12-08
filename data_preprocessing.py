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

# feature csv headers
features_headers = ["group_id", "name", "session", "label", "repetition", 
                    "01_mav", "02_mav", "03_mav", "04_mav", "05_mav", "06_mav", "07_mav", "08_mav", 
                    "01_rms", "02_rms", "03_rms", "04_rms", "05_rms", "06_rms", "07_rms", "08_rms"]

# path to non-overlapping csv
nsw_path = Path("data/feature_nsw.csv")
# path to overlapping csv
osw_path = Path("data/feature_osw.csv")

# channel columns
channels = ["ch_01","ch_02","ch_03","ch_04","ch_05","ch_06","ch_07","ch_08"]

# number of samples in a window
window_length = 40

# step size for overlapping window
step = 20

# ====================== READ SESSION DATA ======================
# function to read session files and collect samples by gesture
def read_sessions(session_file):
    groups = []
    previous_details = None

    with open(session_file, newline="") as csvfile:
        reader = csv.DictReader(csvfile)    # row[column]

        for row in reader:
            phase = row["phase"].strip()
            label = row["label"].strip()

            # skip row and start a new group
            if phase == "moving" or label == "neutral":
                previous_details = None
                continue

            details = [row["name"], row["session"], row["label"], row["repetition"]]

            # start new sample list when gesture or repetition changes
            if details != previous_details:
                samples = []
                groups.append((details, samples))
                previous_details = details

            # get the 8 channel readings and append to samples
            sample = [float(row[channel]) for channel in channels]
            samples.append(sample)

    return groups


# ====================== FEATURE CSV ======================
# function to write headers into feature CSV files
def create_feature_csv(filepath):
    with open(filepath, "w", newline="") as nswfile:
        csv_writer = csv.writer(nswfile)
        # write headers into the csv file
        csv_writer.writerow(features_headers)


# function to write calculated features into the feature CSV files
def write_calculated_features(filepath, details, windows):
    with open(filepath, "a", newline="") as csvfile:
        csv_writer = csv.writer(csvfile)

        for window in windows:
            # calculate MAV and RMS for all channels
            mav_values = calculate_mav(window)
            rms_values = calculate_rms(window)

            # write group details and feature values into 1 row
            csv_row = details + mav_values + rms_values
            csv_writer.writerow(csv_row)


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
    # create csv file for non-overlapping sliding window features
    create_feature_csv(nsw_path)
    # create csv file for overlapping sliding window features
    create_feature_csv(osw_path)

    group_id = 1

    for session_file in session_files:
        groups = read_sessions(session_file)

        # group by session
        for group_id, session_file in enumerate(session_files):
            groups = read_sessions(session_file)

            # create windows sepaartely for each gesture
            for details, samples in groups:
                # insert group id in the first column
                details_with_id = [group_id] + details

                # create NSW windows and write features
                nsw_windows = nsw_window(samples)
                write_calculated_features(nsw_path, details_with_id, nsw_windows)

                # create OSW windows and write features
                osw_windows = osw_window(samples)
                write_calculated_features(osw_path, details_with_id, osw_windows)

            group_id += 1


if __name__ == "__main__":
    main()
