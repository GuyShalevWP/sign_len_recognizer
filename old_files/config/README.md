# SignIt - Config

## JSON File Structure:

In case you would like to add more languages to this app you will need to follow this JSON structure

    .
    ├── config      # Compiled files (alternatively `dist`)
    │ ├── **new**   # Documentation files (alternatively `doc`)
    ├── media       # Source files (alternatively `lib` or `app`)
    ├── model       # Automated tests (alternatively `spec` or `tests`)
    ├── module      # Tools and utilities
    ├── utils       # Tools and utilities
    ├── README.md
    └── app.py
    └── ...

```
{
    "landmarks_file_path": "./data/landmarks/**lan**/...",
    "model_file_path": "./model/**lan**/...",
    "example_image_path": "./media/sign_**lan**/**lan**/images",
    "sign_labels": {
    }
}
```
