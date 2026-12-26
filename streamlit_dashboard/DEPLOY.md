# Zippto Night Owl | Streamlit deployment

This self-contained dashboard runs from aggregate CSV files. No raw order workbook, private customer identifiers, secrets or API keys are needed to run it.

## 1. Add the folder to the GitHub repository

Copy the entire streamlit_dashboard folder (including data and requirements.txt) into the existing Zippto-Night-Owl-Analytics repository. From the repository's root in VS Code:

    git add streamlit_dashboard
    git commit -m "Add interactive Streamlit analytics dashboard"
    git push origin main

## 2. Test locally (optional)

From the repository root:

    python -m pip install -r streamlit_dashboard/requirements.txt
    python -m streamlit run streamlit_dashboard/app.py

The five views can be selected in the sidebar. Overview and profitability have city/date filters; experiment, customer and forecast views use the full post-launch period.

## 3. Publish on Streamlit Community Cloud

1. Open https://share.streamlit.io and sign in with GitHub.
2. Select Create app, then Yup, I have an app.
3. Repository: bhavleen-tech/Zippto-Night-Owl-Analytics
4. Branch: main
5. Main file path: streamlit_dashboard/app.py
6. Optional app URL: zippto-night-owl-analytics (if available).
7. Select Python 3.12 in Advanced settings if necessary, and select Deploy.
8. Confirm the application's sharing setting is public and searchable.
9. Open its actual streamlit.app URL in an incognito window, without logging in. Check all five sections.
10. Paste the verified live URL in the hackathon submission field.

Do not submit a GitHub link or localhost URL as the live dashboard link.

## Source and reproducibility

The aggregate input files were computed from the official Zippto Night Owl v1.1 dataset and the cleaned post-launch orders_with_economics Excel sheet. The scope is 28 September–22 November 2026. The order volume and contribution totals were reconciled.

Optional: To rebuild the inputs from the same source material, install openpyxl and run:

    python -m pip install openpyxl
    python streamlit_dashboard/build_data.py --workbook "path/to/cleaned_dashboard.xlsx" --dataset "path/to/zippto_v1.1.zip"

The public snapshot contains no per-order or per-customer identifiers. The forecast is an illustrative, unvalidated linear trend based on eight actual weeks; it is not a guarantee.
