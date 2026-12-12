# S22 Backup - Service Centre Data Backup and Restore

## Project details
- Project title: Service Centre Data Backup and Restore
- Project name: S22 Backup
- Difficulty: Medium
- Domain: Service Centre
- Language: Python
- GUI: Tkinter
- Database: SQLite

## Objective
To maintain service-centre customer and repair records and protect them by creating database backup files and restoring data when required.

## Main features
1. Add customer/device service records.
2. View all service records.
3. Update a selected record.
4. Delete a selected record.
5. Create a timestamped database backup.
6. Restore records from a selected backup.
7. Automatically create a safety backup before restoring.

## Requirements
- Python 3.9 or later
- Tkinter (usually included with standard Python on Windows)
- SQLite (included with Python)

No pip installation is normally required.

## How to run
1. Extract the ZIP file.
2. Open the `S22_Backup_Service_Centre` folder.
3. Open Command Prompt in that folder.
4. Run: `python main.py`
5. Add service records using the form.
6. Click **Create Backup** to save a backup in the `backups` folder.
7. Click **Restore Backup**, select a `.db` backup file, and confirm.

## Sample test data
- Customer Name: Ravi Kumar
- Phone Number: 9876543210
- Device / Model: Samsung S22
- Problem / Issue: Display problem
- Service Date: 2026-12-10
- Status: Pending

## Expected output
A desktop window titled **S22 Backup - Service Centre Management** opens. The left side contains the service-record form. The right side displays saved records and Backup/Restore buttons. Adding a record displays it in the table. Creating a backup generates a `.db` file inside `backups`. Restoring a backup reloads the saved records into the application.

## Database table
`service_records(id, customer_name, phone, device, issue, service_date, status)`

## Project flow
Start -> Open application -> Add / Update / Delete service records -> Create backup -> If data is lost, select backup -> Confirm restore -> Records recovered.

## Important note
Test restore using sample data first. Keep backup files on a separate drive or secure cloud location for real service-centre use. This is a student project and does not include user login or encryption.
