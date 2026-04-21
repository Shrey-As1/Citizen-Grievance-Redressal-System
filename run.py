from app import create_app

app = create_app()

if __name__ == '__main__':
    # Initial seed check or just run
    app.run(debug=True)
