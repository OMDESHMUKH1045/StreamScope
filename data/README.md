# Data

`raw/netflix_titles.csv` is a 3.4 MB snapshot of Netflix movie and TV catalog metadata, archived by Zenodo and attributed there to the [Kaggle Netflix Movies and TV Shows dataset by Shivam Bansal](https://www.kaggle.com/datasets/shivamb/netflix-shows). The archived record is [Zenodo record 13925131](https://zenodo.org/records/13925131). Source metadata describes the catalog through 2021. This is a static snapshot, not a live Netflix feed.

The application loads the bundled file by default. To use another compatible CSV, set `STREAMSCOPE_DATA_PATH` to its path (absolute or relative to the project root). Required fields are `title` and `type`; other fields are optional. Common source-header aliases are normalized by the loader.

The source contains maturity classifications such as TV-MA and PG-13, not audience ratings, revenue, watch hours, or popularity. StreamScope does not infer or fabricate those metrics.
