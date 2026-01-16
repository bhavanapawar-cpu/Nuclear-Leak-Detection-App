# Visualization Guide

This guide explains all the visualizations that will be generated when you run the complete pipeline.

## Generated Visualizations

When you run `python data_mining_pipeline.py` or `python run_complete_pipeline.py`, the following visualizations will be created in `results/mining_results/`:

### 1. Comprehensive Dashboard (`comprehensive_dashboard.png`)
A 2x3 grid dashboard containing:
- **Correlation Heatmap**: Shows correlations between key sensors
- **Risk Level Distribution**: Pie chart showing proportion of risk levels
- **Sump Flow by Risk Level**: Box plot comparing sump flow for different risk levels
- **Radiation Levels Over Time**: Time series with leak events marked
- **Key Feature Distributions**: Histogram of standardized feature values
- **PCA Scatter Plot**: PC1 vs PC2 colored by risk level

### 2. Individual Analysis Plots

#### Correlation Analysis
- `correlation_heatmap_key_sensors.png`: Heatmap showing pairwise correlations between 11 key sensors

#### Risk Analysis
- `risk_level_distribution.png`: Pie chart of risk level proportions
- `sump_flow_by_risk_level.png`: Box plot showing sump flow distribution by risk level
- `risk_level_distribution_over_time.png`: Stacked area chart showing risk levels over time

#### Time Series Analysis
- `radiation_levels_over_time.png`: Line plot of radiation levels with leak events highlighted
- `pc1_over_time.png`: PC1 scores over time with leak events marked

#### Feature Analysis
- `key_feature_distributions.png`: Histogram showing distributions of sump_flow, radiation_index, and hydraulic_imbalance_index
- `feature_correlation_with_leaks.png`: Horizontal bar chart showing correlation of features with leak events
- `feature_importance_random_forest.png`: Horizontal bar chart of top 15 most important features

#### PCA Analysis
- `pca_risk_levels.png`: Scatter plot of PC1 vs PC2 colored by risk level
- `pca_explained_variance.png`: Bar chart showing explained variance for each principal component
- `pca_feature_loadings.png`: Biplot showing feature loadings on PC1 and PC2
- `pca_visualization.png`: Original PCA scatter plot

### 3. Model Performance Plots

#### Classification
- `binary_confusion_matrix.png`: Confusion matrix for binary leak detection
- `confusion_matrix_random_forest.png`: Confusion matrix for Random Forest model
- `classification_accuracy_comparison.png`: Bar chart comparing accuracy across all classification models
- `roc_curve_decision_tree.png`: ROC curve for Decision Tree model

#### Regression
- `regression_scatter.png`: Scatter plot of predicted vs actual leak rates
- `regression_r2_comparison.png`: Bar chart comparing R² scores across regression models

### 4. Model Comparison Plots
- `binary_model_comparison.png`: 2x2 grid comparing accuracy, precision, recall, and F1-score for binary classification
- `multiclass_model_comparison.png`: Similar comparison for multi-class classification

## How to View the Visualizations

1. **Navigate to results folder:**
   ```bash
   cd results/mining_results
   ```

2. **Open images:**
   - On Windows: Double-click any PNG file
   - On Linux/Mac: Use image viewer or `open` command

3. **All visualizations are high-resolution (300 DPI)** suitable for:
   - Project reports
   - Presentations
   - Documentation

## Visualization Details

### Color Schemes
- **Risk Levels**: 
  - Normal: Green
  - Low Risk: Yellow
  - Medium Risk: Orange
  - High Risk: Red

### Plot Specifications
- **Resolution**: 300 DPI (print quality)
- **Format**: PNG
- **Size**: Optimized for readability (typically 8-14 inches)

### Key Insights from Visualizations

1. **Correlation Heatmap**: Identifies which sensors are highly correlated (useful for feature selection)

2. **PCA Plots**: Show how well risk levels are separated in reduced-dimensional space

3. **Feature Importance**: Reveals which sensors are most critical for leak detection

4. **Time Series**: Shows temporal patterns and when leaks occurred

5. **Model Comparisons**: Help identify the best-performing models

## Customization

To customize visualizations, edit:
- `src/visualization/advanced_visualizer.py` - Individual plot functions
- `data_mining_pipeline.py` - Which plots to generate

## Troubleshooting

### Issue: Plots not generated
- Make sure you've run the complete pipeline first
- Check that processed data exists in `data/processed/`
- Verify matplotlib and seaborn are installed

### Issue: Plots look different
- Different random seeds may produce slightly different results
- Data variations will affect visualizations
- This is expected and normal

### Issue: Missing plots
- Some plots require specific data (e.g., PCA plots need PCA components)
- Check logs for warnings about missing data

## Next Steps

After viewing the visualizations:
1. Review model performance metrics
2. Identify most important features
3. Analyze temporal patterns
4. Use insights for model improvement

