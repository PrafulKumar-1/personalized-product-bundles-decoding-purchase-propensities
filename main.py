import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

# Generate synthetic customer data
np.random.seed(42)
n_customers = 100

customer_data = {
    'customer_id': range(1, n_customers + 1),
    'total_spent': np.random.randint(50, 500, n_customers),
    'num_purchases': np.random.randint(1, 10, n_customers),
    'avg_session_duration': np.random.randint(60, 600, n_customers), # seconds
    'pages_visited': np.random.randint(5, 30, n_customers),
    'category_affinity_1': np.random.rand(n_customers), # Example: Electronics
    'category_affinity_2': np.random.rand(n_customers), # Example: Clothing
    'category_affinity_3': np.random.rand(n_customers)  # Example: Home Goods
}

df = pd.DataFrame(customer_data)

# Data Preprocessing: Scaling
scaler = StandardScaler()
scaled_features = scaler.fit_transform(df[['total_spent', 'num_purchases', 'avg_session_duration', 'pages_visited', 'category_affinity_1', 'category_affinity_2', 'category_affinity_3']])
scaled_df = pd.DataFrame(scaled_features, columns=['total_spent', 'num_purchases', 'avg_session_duration', 'pages_visited', 'category_affinity_1', 'category_affinity_2', 'category_affinity_3'])

# Determine optimal number of clusters using Silhouette Score
silhouette_scores = []
for n_clusters in range(2, 6):
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    cluster_labels = kmeans.fit_predict(scaled_df)
    silhouette_avg = silhouette_score(scaled_df, cluster_labels)
    silhouette_scores.append(silhouette_avg)

# Choose the number of clusters with the highest silhouette score
optimal_clusters = np.argmax(silhouette_scores) + 2 # Add 2 because we started from 2 clusters

# Perform KMeans clustering
kmeans = KMeans(n_clusters=optimal_clusters, random_state=42, n_init=10)
df['cluster'] = kmeans.fit_predict(scaled_df)

# Analyze clusters
cluster_summary = df.groupby('cluster').agg({
    'total_spent': 'mean',
    'num_purchases': 'mean',
    'avg_session_duration': 'mean',
    'pages_visited': 'mean',
    'category_affinity_1': 'mean',
    'category_affinity_2': 'mean',
    'category_affinity_3': 'mean',
    'customer_id': 'count'
}).rename(columns={'customer_id': 'customer_count'})

print("Cluster Summary:")
print(cluster_summary)

# Example Product Bundling Logic (based on cluster characteristics)
def generate_bundle(cluster_id, cluster_data):
    """Generates a personalized product bundle based on cluster characteristics."""
    cluster_profile = cluster_data.loc[cluster_id]

    # Example: If category_affinity_1 is high, recommend products from that category
    if cluster_profile['category_affinity_1'] > 0.5:
        bundle = ["Electronics Product A", "Electronics Product B", "Accessory for Electronics"]
    elif cluster_profile['category_affinity_2'] > 0.5:
        bundle = ["Clothing Item 1", "Clothing Item 2", "Matching Accessory"]
    else:
        bundle = ["Home Good 1", "Home Good 2", "Related Home Decor Item"]

    return bundle

# Generate bundles for each cluster
bundles = {}
for cluster_id in df['cluster'].unique():
    bundles[cluster_id] = generate_bundle(cluster_id, cluster_summary)

print("\nPersonalized Product Bundles:")
for cluster_id, bundle in bundles.items():
    print(f"Cluster {cluster_id}: {bundle}")

# Visualization (example: scatter plot of two features, colored by cluster)
plt.figure(figsize=(8, 6))
sns.scatterplot(x='total_spent', y='num_purchases', hue='cluster', data=df, palette='viridis')
plt.title('Customer Segmentation')
plt.xlabel('Total Spent')
plt.ylabel('Number of Purchases')
plt.show()