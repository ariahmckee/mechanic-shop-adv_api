from marshmallow import fields

from app.extensions import ma
from app.models import Ticket


class TicketSchema(ma.SQLAlchemyAutoSchema):
    mechanic_ids = ma.Method("get_mechanic_ids", dump_only=True)
    
    class Meta:
        model = Ticket
        include_fk = True
        
    def get_mechanic_ids(self, ticket):
        return [mechanic.id for mechanic in ticket.mechanics]
    
class EditTicketSchema(ma.Schema):
    add_ids = fields.List(fields.Int(), required=True)
    remove_ids = fields.List(fields.Int(), required=True)
    class Meta:
        fields = ("add_ids", "remove_ids")

ticket_schema = TicketSchema()
tickets_schema = TicketSchema(many=True)
return_ticket_schema = TicketSchema (exclude=["customer_id"])
edit_ticket_schema = EditTicketSchema()
