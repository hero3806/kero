from structs.bot import Kero

from .dataclasses import Mail
from .dataclasses import User

class KmailService:
    def __init__(self, client: Kero):
        self.client = client
    
    async def send(
        self,
        sender_id: int,
        body: str,
        recipient_id: int | None = None,
    ) -> Mail:
        row = await self.client.db.fetchrow(
            """
            INSERT INTO kmail_mails (
                sender_id,
                recipient_id,
                body
            )
            VALUES ($1, $2, $3)
            RETURNING mail_id, sender_id, recipient_id, body
            """,
            sender_id,
            recipient_id,
            body,
        )
        
        if not row:
            print("[KERO.KMAILSERVICE] (error) An error ocured while processing the mail, the mail was not pushed to the database.")
            return
        
        print("[KERO.KMAILSERVICE] Succesfully pushed the mail to the database!")

        return Mail(
            id=row["mail_id"],
            sender_id=row["sender_id"],
            recipient_id=row["recipient_id"],
            body=row["body"],
        )
    
    async def get_feed(self, mails: int) -> list[Mail]:
        rows = await self.client.db.fetch(
            """
            SELECT mail_id, sender_id, recipient_id, body
            FROM kmail_mails
            WHERE recipient_id IS NULL
            ORDER BY mail_id DESC
            LIMIT $1
            """,
            mails
        )

        return [
            Mail(
                id=row["mail_id"],
                body=row["body"],
                sender_id=row["sender_id"],
                recipient_id=row["recipient_id"],
            )
            for row in rows
        ]
    
    async def register(self, user_id: int, name: str) -> User | None:
        row = await self.client.db.fetchrow(
            """
            INSERT INTO kmail_users (
                user_id,
                pen_name
            )
            VALUES ($1, $2)
            ON CONFLICT (user_id) DO NOTHING
            RETURNING user_id, pen_name, dm_user
            """,
            user_id,
            name,
        )
        
        if row is None:
            return None

        return User(
            id=row["user_id"],
            pen_name=row["pen_name"],
            dm_user=row["dm_user"]
        )
    
    async def save_mail(self, user_id: int, mail_id: int) -> bool:
        row = await self.client.db.fetchrow(
            """
            INSERT INTO kmail_saved_mails (
                user_id,
                mail_id
            )
            VALUES ($1, $2)
            ON CONFLICT (user_id, mail_id) DO NOTHING
            RETURNING user_id, mail_id
            """,
            user_id,
            mail_id,
        )

        return row is not None
    
    async def unsave_mail(self, user_id: int, mail_id: int) -> bool:
        row = await self.client.db.fetchrow(
            """
            DELETE FROM kmail_saved_mails
            WHERE user_id = $1
            AND mail_id = $2
            RETURNING user_id, mail_id
            """,
            user_id,
            mail_id,
        )

        return row is not None
    
    async def get_saved_mails(self, user_id: int) -> list[Mail]:
        rows = await self.client.db.fetch(
            """
            SELECT
                m.mail_id,
                m.body,
                m.sender_id,
                m.recipient_id
            FROM kmail_saved_mails s
            JOIN kmail_mails m
                ON m.mail_id = s.mail_id
            WHERE s.user_id = $1
            ORDER BY m.mail_id DESC
            """,
            user_id,
        )

        return [
            Mail(
                id=row["mail_id"],
                body=row["body"],
                sender_id=row["sender_id"],
                recipient_id=row["recipient_id"],
            )
            for row in rows
        ]
    
    async def get_user_mails(self, user_id: int) -> list[Mail]:
        rows = await self.client.db.fetch(
            """
            SELECT
                mail_id,
                body,
                sender_id,
                recipient_id
            FROM kmail_mails
            WHERE sender_id = $1
            OR recipient_id = $1
            ORDER BY mail_id DESC
            """,
            user_id,
        )

        return [
            Mail(
                id=row["mail_id"],
                body=row["body"],
                sender_id=row["sender_id"],
                recipient_id=row["recipient_id"],
            )
            for row in rows
        ]
        
    async def update_user_info(
        self,
        user_id: int,
        *,
        pen_name: str | None = None,
        dm_user: bool | None = None,
    ) -> User | None:
        updates = []
        values = [user_id]
        param = 2

        if pen_name is not None:
            updates.append(f"pen_name = ${param}")
            values.append(pen_name)
            param += 1

        if dm_user is not None:
            updates.append(f"dm_user = ${param}")
            values.append(dm_user)
            param += 1

        if not updates:
            return await self.get_user_info(user_id)

        row = await self.client.db.fetchrow(
            f"""
            UPDATE kmail_users
            SET {", ".join(updates)}
            WHERE user_id = $1
            RETURNING user_id, pen_name, dm_user
            """,
            *values,
        )

        if row is None:
            return None

        return User(
            id=row["user_id"],
            pen_name=row["pen_name"],
            dm_user=row["dm_user"],
        )


    async def get_user_info(self, user_id: int) -> User | None:
        row = await self.client.db.fetchrow(
            """
            SELECT
                user_id,
                pen_name,
                dm_user
            FROM kmail_users
            WHERE user_id = $1
            """,
            user_id,
        )

        if row is None:
            return None

        return User(
            id=row["user_id"],
            pen_name=row["pen_name"],
            dm_user=row["dm_user"],
        )
        
    async def has_dms_enabled(self, user_id: int) -> bool:
        result = await self.client.db.fetchval(
            """
            SELECT dm_user
            FROM kmail_users
            WHERE user_id = $1
            """,
            user_id,
        )

        return result if result is not None else False
        
    async def is_user_registered(self, user_id: int) -> bool:
        return await self.get_user_info(user_id) != None


    async def get_mail(self, mail_id: int) -> Mail | None:
        row = await self.client.db.fetchrow(
            """
            SELECT
                mail_id,
                body,
                sender_id,
                recipient_id
            FROM kmail_mails
            WHERE mail_id = $1
            """,
            mail_id,
        )

        if row is None:
            return None

        return Mail(
            id=row["mail_id"],
            body=row["body"],
            sender_id=row["sender_id"],
            recipient_id=row["recipient_id"],
        )