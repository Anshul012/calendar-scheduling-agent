def normalize_participant_emails(emails):
    normalized_emails = [
        email.strip().lower()
        for email in (emails or [])
    ]
    if any(not email for email in normalized_emails):
        raise ValueError("Participant email addresses cannot be empty")
    if len(normalized_emails) != len(set(normalized_emails)):
        raise ValueError("Duplicate participants are not allowed")
    return normalized_emails


def resolve_participant_ids(cursor, participant_emails):
    if not participant_emails:
        return []

    placeholders = ",".join("?" for _ in participant_emails)
    cursor.execute(f"""
        SELECT Idpk, Email
        FROM Users
        WHERE LOWER(Email) IN ({placeholders})
        AND IsActive = 1
    """, tuple(participant_emails))

    email_to_id = {
        row["Email"].lower(): row["Idpk"]
        for row in cursor.fetchall()
    }
    missing_emails = set(participant_emails) - set(email_to_id)
    if missing_emails:
        raise ValueError(
            "Unknown or inactive participant email(s): "
            + ", ".join(sorted(missing_emails))
        )
    return [email_to_id[email] for email in participant_emails]


def resolve_organizer(cursor, name, email=None):
    name = name.strip()
    if not name:
        raise ValueError("Organizer name is required")

    cursor.execute("""
        SELECT Idpk, Name, Email
        FROM Users
        WHERE IsActive = 1
        AND Name = ? COLLATE NOCASE
        ORDER BY Email COLLATE NOCASE
    """, (name,))
    matches = [dict(row) for row in cursor.fetchall()]

    if email:
        normalized_email = email.strip().lower()
        matches = [
            user for user in matches
            if user["Email"].strip().lower() == normalized_email
        ]
    if not matches:
        raise ValueError(
            f"No active directory user matches organizer '{name}'."
        )
    if len(matches) > 1:
        choices = ", ".join(user["Email"] for user in matches)
        raise ValueError(
            f"Multiple users named '{name}' found. Specify an email: {choices}"
        )
    return matches[0]


def attach_meeting_people(cursor, meetings):
    if not meetings:
        return meetings

    meeting_ids = [meeting["Idpk"] for meeting in meetings]
    placeholders = ",".join("?" for _ in meeting_ids)
    cursor.execute(f"""
        SELECT mum.MeetingId, mum.UserId, mum.IsOrganizer, u.Name, u.Email
        FROM MeetingUserMapping mum
        INNER JOIN Users u ON u.Idpk = mum.UserId
        WHERE mum.MeetingId IN ({placeholders})
        AND mum.IsActive = 1
        ORDER BY mum.IsOrganizer DESC, u.Name COLLATE NOCASE
    """, tuple(meeting_ids))

    people_by_meeting = {}
    for row in cursor.fetchall():
        person = {
            "user_id": row["UserId"],
            "name": row["Name"],
            "email": row["Email"]
        }
        people = people_by_meeting.setdefault(
            row["MeetingId"],
            {"organizer": None, "participants": []}
        )
        if row["IsOrganizer"]:
            people["organizer"] = person
        else:
            people["participants"].append(person)

    for meeting in meetings:
        people = people_by_meeting.get(
            meeting["Idpk"],
            {"organizer": None, "participants": []}
        )
        if people["organizer"] is None:
            cursor.execute("""
                SELECT Idpk, Name, Email FROM Users WHERE Idpk = ?
            """, (meeting["ScheduledBy"],))
            organizer = cursor.fetchone()
            if organizer:
                people["organizer"] = {
                    "user_id": organizer["Idpk"],
                    "name": organizer["Name"],
                    "email": organizer["Email"]
                }
        meeting["organizer"] = people["organizer"]
        meeting["participants"] = people["participants"]
    return meetings
