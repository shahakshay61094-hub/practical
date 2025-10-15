# ===================== Library Dashboard Project (Revised for library_transactions.csv) =====================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set a style for better plot aesthetics
sns.set_theme(style="whitegrid")

class LibraryDashboard:
    def __init__(self):
        self.df = None

    def load_data(self, file_path):
        """Load and validate the dataset for library_transactions.csv"""
        try:
            df = pd.read_csv(file_path)
        except Exception as e:
            # Propagate the error with a more specific message
            raise ValueError(f"File loading error: {e}") from e

        # --- REVISED: Expected columns for library_transactions.csv ---
        expected_cols = ["Transaction ID", "Date (YYYY-MM-DD)", "User ID", "Book Title", "Genre", "Borrowing Duration (Days)"]
        
        # Standardize columns for easier access (e.g., replace spaces with underscores)
        df.columns = df.columns.str.replace(r'[\s\(\)-]+', '_', regex=True).str.strip('_')
        
        # Check if the necessary columns (after renaming/standardizing) are present
        required_cols_map = {
            "Date_YYYY_MM_DD": "Date", 
            "User_ID": "User_ID", 
            "Book_Title": "Item_ID", 
            "Borrowing_Duration_Days": "Duration"
        }
        
        # Perform the actual check on the standardized column names
        if not all(col in df.columns for col in required_cols_map.keys()):
            missing_cols = [col for col in required_cols_map.keys() if col not in df.columns]
            raise ValueError(f"❌ Missing required columns in CSV file. Missing: {missing_cols}")

        # --- Data Cleaning and Type Conversion ---
        
        # 1. Convert Date column to datetime (used as the 'timestamp' equivalent)
        df['Date'] = pd.to_datetime(df['Date_YYYY_MM_DD'], errors='coerce')
        
        # 2. Rename columns to be descriptive and compatible with the original logic (conceptually)
        df = df.rename(columns={
            'User_ID': 'user_id',
            'Book_Title': 'item_id',
            'Borrowing_Duration_Days': 'duration', # This replaces 'progress' conceptually
            'Date': 'timestamp' # This is used for time series analysis
        })
        
        # 3. Drop rows with missing essential data
        df = df.dropna(subset=['user_id', 'item_id', 'duration', 'timestamp'])

        # 4. Ensure numeric duration
        df['duration'] = pd.to_numeric(df['duration'], errors='coerce')
        df = df.dropna(subset=['duration'])

        self.df = df
        print("✅ Data loaded successfully!\n")
        print(f"Total records loaded: {len(df)}")

    def calculate_statistics(self):
        """Calculate summary statistics"""
        if self.df is None:
            raise ValueError("⚠️ Please load data first.")

        total_users = self.df['user_id'].nunique()
        total_items = self.df['item_id'].nunique()
        # REVISED: 'duration' replaces 'progress'
        avg_duration = self.df['duration'].mean() 
        busiest_day = self.df['timestamp'].dt.date.value_counts().idxmax()

        return {
            "total_users": total_users,
            "total_items": total_items,
            # REVISED: Key name changed
            "average_borrowing_duration": avg_duration, 
            "busiest_day": busiest_day
        }

    # REVISED: 'min_duration'/'max_duration' replaces 'min_progress'/'max_progress'
    def filter_interactions(self, user_id=None, item_id=None, date_range=None, min_duration=None, max_duration=None):
        """Filter records based on parameters"""
        if self.df is None:
            raise ValueError("⚠️ Please load data first.")

        result = self.df.copy()
        if user_id:
            result = result[result['user_id'] == user_id]
        if item_id:
            result = result[result['item_id'] == item_id]
        if date_range:
            start, end = date_range
            result = result[
                (result['timestamp'] >= pd.to_datetime(start))
                & (result['timestamp'] <= pd.to_datetime(end))
            ]
        # REVISED: Filtering on 'duration'
        if min_duration is not None:
            result = result[result['duration'] >= min_duration]
        if max_duration is not None:
            result = result[result['duration'] <= max_duration]
        return result

    def generate_report(self):
        """Generate and print summary report"""
        stats = self.calculate_statistics()
        report = (
            f"\n📊 Summary Report\n"
            f"---------------------------------\n"
            f"Total Unique Users: {stats['total_users']}\n"
            f"Total Unique Items (Books): {stats['total_items']}\n"
            # REVISED: Key name and context changed
            f"Average Borrowing Duration (Days): {stats['average_borrowing_duration']:.2f}\n"
            f"Busiest Day (Most Transactions): {stats['busiest_day']}\n"
            f"---------------------------------\n"
        )
        print(report)

    # Plotting functions are mostly unchanged, just using the new 'duration' column (conceptually similar to 'progress')
    
    def plot_user_activity(self):
        """Top 10 most active users (based on transaction count)"""
        if self.df is None:
            raise ValueError("⚠️ Please load data first.")
        plt.figure(figsize=(8, 5))
        counts = self.df['user_id'].astype(str).value_counts().head(10) # Convert ID to string for plotting
        sns.barplot(x=counts.values, y=counts.index, palette="viridis")
        plt.xlabel('Number of Transactions')
        plt.ylabel('User ID')
        plt.title('Top 10 Most Active Users')
        plt.tight_layout()
        plt.show()

    def plot_item_popularity(self):
        """Top 10 most interacted items (books)"""
        if self.df is None:
            raise ValueError("⚠️ Please load data first.")
        plt.figure(figsize=(8, 5))
        counts = self.df['item_id'].value_counts().head(10)
        # Check if book titles are too long
        if counts.index.str.len().max() > 25:
             plt.subplots_adjust(left=0.3)
        sns.barplot(x=counts.values, y=counts.index, palette="mako")
        plt.xlabel('Number of Transactions')
        plt.ylabel('Book Title')
        plt.title('Top 10 Most Popular Books')
        plt.tight_layout()
        plt.show()

    def plot_duration_trend(self):
        """Average borrowing duration trend over time"""
        if self.df is None:
            raise ValueError("⚠️ Please load data first.")
        plt.figure(figsize=(8, 5))
        daily_avg = self.df.groupby(self.df['timestamp'].dt.date)['duration'].mean()
        sns.lineplot(x=daily_avg.index, y=daily_avg.values, marker='o')
        plt.xlabel('Date')
        plt.ylabel('Average Borrowing Duration (Days)')
        plt.title('Average Borrowing Duration Trend Over Time')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()
    
    # Renaming this function to better reflect the new 'duration' metric
    plot_progress_trend = plot_duration_trend

    def plot_heatmap(self):
        """Heatmap of activity by weekday and hour"""
        if self.df is None:
            raise ValueError("⚠️ Please load data first.")
        self.df['Weekday'] = self.df['timestamp'].dt.day_name()
        self.df['Hour'] = self.df['timestamp'].dt.hour
        pivot = self.df.pivot_table(index='Weekday', columns='Hour', values='user_id', aggfunc='count')
        # Ensure consistent order of weekdays
        pivot = pivot.reindex(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'])
        plt.figure(figsize=(10, 6))
        sns.heatmap(pivot, cmap="YlGnBu", linewidths=.5, cbar_kws={'label': 'Number of Transactions'})
        plt.title('Transaction Activity Heatmap: Weekday vs Hour')
        plt.tight_layout()
        plt.show()


# ===================== Interactive Menu (Revised for new metrics) =====================

def main():
    dashboard = LibraryDashboard()

    while True:
        print("\n========== 📚 Library Interaction Dashboard ==========")
        print("1. Load Dataset")
        print("2. Generate Summary Report")
        print("3. Filter Transactions")
        print("4. Plot User Activity (Top Users)")
        print("5. Plot Book Popularity (Top Items)")
        print("6. Plot Duration Trend (Over Time)")
        print("7. Plot Activity Heatmap (Weekday vs Hour)")
        print("8. Exit")

        choice = input("\nEnter your choice (1-8): ")

        if choice == '1':
            file_path = input("Enter CSV file path (e.g., library_transactions.csv): ").strip()
            try:
                if os.path.exists(file_path):
                    dashboard.load_data(file_path)
                else:
                    print("❌ File not found. Please check the path.")
            except ValueError as e:
                print(e)

        elif choice == '2':
            if dashboard.df is not None:
                dashboard.generate_report()
            else:
                print("⚠️ Please load data first.")

        elif choice == '3':
            if dashboard.df is None:
                print("⚠️ Load data first.")
                continue
            
            # REVISED: Prompts to match 'User ID' and 'Book Title' columns
            user_id_input = input("Enter User ID to filter (e.g., U001) or press Enter to skip: ").strip() or None
            item_id_input = input("Enter Book Title to filter (e.g., Dune) or press Enter to skip: ").strip() or None
            start = input("Enter start date (YYYY-MM-DD) or press Enter to skip: ").strip() or None
            end = input("Enter end date (YYYY-MM-DD) or press Enter to skip: ").strip() or None
            
            # REVISED: Prompts for duration instead of progress
            min_d = input("Enter minimum borrowing duration (Days) or press Enter to skip: ").strip() or None
            max_d = input("Enter maximum borrowing duration (Days) or press Enter to skip: ").strip() or None
            
            date_range = (start, end) if start and end else None

            try:
                # Type conversion for filtering. user_id is now a string (U001, etc.)
                result = dashboard.filter_interactions(
                    user_id=user_id_input, 
                    item_id=item_id_input,
                    date_range=date_range,
                    min_duration=float(min_d) if min_d else None,
                    max_duration=float(max_d) if max_d else None
                )
                print(f"\nFiltered Results: {len(result)} records found.")
                # Print the head of the result with relevant columns
                print(result[['user_id', 'item_id', 'timestamp', 'duration']].head())
            except Exception as e:
                print(f"❌ An error occurred during filtering: {e}")

        elif choice == '4':
            if dashboard.df is not None:
                dashboard.plot_user_activity()
            else:
                print("⚠️ Please load data first.")

        elif choice == '5':
            if dashboard.df is not None:
                dashboard.plot_item_popularity()
            else:
                print("⚠️ Please load data first.")

        elif choice == '6':
            if dashboard.df is not None:
                # Function name is now plot_duration_trend
                dashboard.plot_duration_trend() 
            else:
                print("⚠️ Please load data first.")

        elif choice == '7':
            if dashboard.df is not None:
                dashboard.plot_heatmap()
            else:
                print("⚠️ Please load data first.")

        elif choice == '8':
            print("👋 Exiting Library Dashboard. Goodbye!")
            break

        else:
            print("❌ Invalid choice. Please select a valid option.")


# ===================== Run the Project =====================

if __name__ == "__main__":
    main()