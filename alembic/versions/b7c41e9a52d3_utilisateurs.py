"""rename users to utilisateurs (french columns, role enum, date_creation)

Revision ID: b7c41e9a52d3
Revises: 914726c3af24
Create Date: 2026-12-22 15:10:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = 'b7c41e9a52d3'
down_revision: Union[str, Sequence[str], None] = '914726c3af24'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

role_enum = postgresql.ENUM('GESTIONNAIRE', 'LIVREUR', 'CLIENT', name='role_utilisateur',
                            create_type=False)


def upgrade() -> None:
    op.rename_table('users', 'utilisateurs')
    op.alter_column('utilisateurs', 'password_hash', new_column_name='mot_de_passe_hash')
    op.alter_column('utilisateurs', 'livreur_id', new_column_name='id_livreur')
    op.alter_column('utilisateurs', 'client_id', new_column_name='id_client_expediteur')

    op.alter_column('utilisateurs', 'email', existing_type=sa.String(), type_=sa.String(255))
    op.alter_column('utilisateurs', 'mot_de_passe_hash', existing_type=sa.String(),
                    type_=sa.String(255))

    op.execute("CREATE TYPE role_utilisateur AS ENUM ('GESTIONNAIRE', 'LIVREUR', 'CLIENT')")
    op.execute("ALTER TABLE utilisateurs ALTER COLUMN role TYPE role_utilisateur "
               "USING role::role_utilisateur")

    op.add_column('utilisateurs', sa.Column(
        'date_creation', sa.DateTime(timezone=True), server_default=sa.func.now(),
        nullable=False))

    op.drop_constraint('users_email_key', 'utilisateurs', type_='unique')
    op.create_index('ix_utilisateurs_email', 'utilisateurs', ['email'], unique=True)
    op.execute("ALTER TABLE utilisateurs RENAME CONSTRAINT users_pkey TO utilisateurs_pkey")

    op.drop_constraint('users_livreur_id_fkey', 'utilisateurs', type_='foreignkey')
    op.drop_constraint('users_client_id_fkey', 'utilisateurs', type_='foreignkey')
    op.create_foreign_key('utilisateurs_id_livreur_fkey', 'utilisateurs', 'livreurs',
                          ['id_livreur'], ['id'], ondelete='RESTRICT')
    op.create_foreign_key('utilisateurs_id_client_expediteur_fkey', 'utilisateurs',
                          'clients_expediteurs', ['id_client_expediteur'], ['id'],
                          ondelete='RESTRICT')
    op.create_unique_constraint('utilisateurs_id_livreur_key', 'utilisateurs', ['id_livreur'])
    op.create_unique_constraint('utilisateurs_id_client_expediteur_key', 'utilisateurs',
                                ['id_client_expediteur'])


def downgrade() -> None:
    op.drop_constraint('utilisateurs_id_client_expediteur_key', 'utilisateurs', type_='unique')
    op.drop_constraint('utilisateurs_id_livreur_key', 'utilisateurs', type_='unique')
    op.drop_constraint('utilisateurs_id_client_expediteur_fkey', 'utilisateurs',
                       type_='foreignkey')
    op.drop_constraint('utilisateurs_id_livreur_fkey', 'utilisateurs', type_='foreignkey')
    op.create_foreign_key('users_client_id_fkey', 'utilisateurs', 'clients_expediteurs',
                          ['id_client_expediteur'], ['id'])
    op.create_foreign_key('users_livreur_id_fkey', 'utilisateurs', 'livreurs',
                          ['id_livreur'], ['id'])

    op.execute("ALTER TABLE utilisateurs RENAME CONSTRAINT utilisateurs_pkey TO users_pkey")
    op.drop_index('ix_utilisateurs_email', table_name='utilisateurs')
    op.create_unique_constraint('users_email_key', 'utilisateurs', ['email'])

    op.drop_column('utilisateurs', 'date_creation')

    op.execute("ALTER TABLE utilisateurs ALTER COLUMN role TYPE VARCHAR USING role::text")
    op.execute("DROP TYPE role_utilisateur")

    op.alter_column('utilisateurs', 'mot_de_passe_hash', existing_type=sa.String(255),
                    type_=sa.String())
    op.alter_column('utilisateurs', 'email', existing_type=sa.String(255), type_=sa.String())

    op.alter_column('utilisateurs', 'id_client_expediteur', new_column_name='client_id')
    op.alter_column('utilisateurs', 'id_livreur', new_column_name='livreur_id')
    op.alter_column('utilisateurs', 'mot_de_passe_hash', new_column_name='password_hash')
    op.rename_table('utilisateurs', 'users')
