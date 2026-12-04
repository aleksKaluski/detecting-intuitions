# Detectiong Intutions
## _A Master Thesis Project_

This project is exploratory study of how we can detect when philosophers rely on intuitions in modern 
anlythic philosophy via various NLP techniques, classifiers and corpus studies. 

## Working with the Project
### 1) Create the Corpus
You can create a fresh, new corpus by adding the entries via a simple GUI designed in `tkinter`. In order to start this phaze run:

```bash
python ./source/construct-corpus.py
``` 
Corpus is saved into the raw JSON file present in `\data\` directory. For each entry to have to provide minimal information, which is: the text that you want to add, `DOI` number or `ISBN` number and the category (discipline of philosophy). 

### 2) Create the Corpus
After constructing the corpus, you can automatically enrich it by running.
```bash
python ./source/enrich-corpus.py
```
This script fetches the relevant metada from Crossref, which makes the future analysis easier. The relevant metada are: `entity_id`, `title`, `author`, `doi`,`references`, `issuded_date`,`publication_type`,`publisher`.

## Sources:
* https://www.geeksforgeeks.org/python/python-gui-tkinter/
* https://ua-libraries-research-data-services.github.io/UALIB_ScholarlyAPI_Cookbook/python/crossref.html