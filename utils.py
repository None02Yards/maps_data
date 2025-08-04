import csv
import os
import pandas as pd
import shutil
import json


def save_to_csv(filepath, headers, rows):
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"✅ Saved {len(rows)} rows to {filepath}")

def summarize_places(csv_path):
    df = pd.read_csv(csv_path)
    df = df[pd.notna(df['Rating'])]

    print("📊 Summary Stats")
    print("Average Rating:", df['Rating'].mean())
    print("Total Places:", len(df))
    print("\nTop 5 by Rating:")
    print(df.sort_values(by='Rating', ascending=False)[['Name', 'Rating']].head(5))
    
    if 'Business Type' in df.columns:
        print("\nCounts by Business Type:")
        print(df['Business Type'].value_counts())


def clean_old_outputs(base_dir="data", keep_last_n=3):
    folders = sorted(
        [f for f in os.listdir(base_dir) if f.startswith("output_")],
        key=lambda name: os.path.getmtime(os.path.join(base_dir, name)),
        reverse=True
    )
    old_folders = folders[keep_last_n:]

    for folder in old_folders:
        path = os.path.join(base_dir, folder)
        try:
            shutil.rmtree(path)
            print(f"🧹 Deleted old folder: {path}")
        except Exception as e:
            print(f"⚠️ Failed to delete {path}: {e}")


def export_summary(csv_path, output_dir, fmt="md"):
    df = pd.read_csv(csv_path)
    summary = {}

    if 'Rating' in df.columns:
        rating_df = df.dropna(subset=['Rating'])
        summary['average_rating'] = round(rating_df['Rating'].mean(), 2)
        summary['top_5_by_rating'] = rating_df.sort_values(by='Rating', ascending=False)[['Name', 'Rating']].head(5).to_dict(orient='records')

    if 'Avg Sentiment' in df.columns:
        sentiments = df['Avg Sentiment'].dropna()
        summary['average_sentiment'] = round(sentiments.mean(), 2)
        summary['sentiment_distribution'] = sentiments.describe().to_dict()

    if fmt == "json":
        report_path = os.path.join(output_dir, "summary.json")
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=4, ensure_ascii=False)
    elif fmt == "md":
        report_path = os.path.join(output_dir, "summary.md")
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(f"# Summary Report\n\n")
            if 'average_rating' in summary:
                f.write(f"**Average Rating:** {summary['average_rating']}\n\n")
                f.write("### Top 5 by Rating:\n")
                for place in summary['top_5_by_rating']:
                    f.write(f"- {place['Name']} — {place['Rating']}\n")
                f.write("\n")
            if 'average_sentiment' in summary:
                f.write(f"**Average Sentiment:** {summary['average_sentiment']}\n\n")
                f.write("### Sentiment Distribution:\n")
                for k, v in summary['sentiment_distribution'].items():
                    f.write(f"- {k.capitalize()}: {round(v, 2)}\n")

    print(f"📝 Exported summary to {report_path}")