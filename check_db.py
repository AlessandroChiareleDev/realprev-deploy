import sqlite3

def check_tipo_depen_data():
    try:
        # Connect to the SQLite database
        conn = sqlite3.connect('python-backend/s2501.db')
        cursor = conn.cursor()

        # Execute a query to select all rows from the tipo_depen table
        cursor.execute("SELECT * FROM tipo_depen")
        rows = cursor.fetchall()

        # Print the results
        if rows:
            print("Conteúdo da tabela 'tipo_depen':")
            for row in rows:
                print(row)
        else:
            print("A tabela 'tipo_depen' está vazia.")

        # Close the connection
        conn.close()

    except sqlite3.Error as e:
        print(f"Ocorreu um erro ao acessar o banco de dados: {e}")

if __name__ == "__main__":
    check_tipo_depen_data()
