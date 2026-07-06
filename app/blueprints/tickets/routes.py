from sqlalchemy import select
from flask import jsonify, request
from marshmallow import ValidationError
from app.models import Customer, Mechanic, Ticket, db
from app.extensions import limiter, cache
from .schemas import ticket_schema, tickets_schema, return_ticket_schema, edit_ticket_schema
from . import tickets_bp
from app.utils.util import token_required

# CREATE NEW SERVICE TICKET
@tickets_bp.route("/", methods=['POST'])
@limiter.limit("30 per hour")
def create_ticket():
    try:
        # ticket_schema.load(request.json) handles deserialization and validation of incoming data.
        ticket_data = ticket_schema.load(request.json)
    # If validation fails, a ValidationError is raised and handled with a 400 response.
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    customer = db.session.get(Customer, ticket_data['customer_id'])
    if not customer:
        return jsonify({"error": "Customer not found."}), 404
    
    new_ticket = Ticket(**ticket_data)
    db.session.add(new_ticket)
    db.session.commit()
    return ticket_schema.jsonify(new_ticket), 201

# GET ALL TICKETS
# This is now a route for the logged in customer to get all of their service tickets, rather than an employee getting them for a certain customer
@tickets_bp.route("/", methods=['GET'])
@token_required
@limiter.limit("50 per hour")
def get_tickets(customer_id):
    query = select(Ticket).where(Ticket.customer_id == customer_id)
    tickets = db.session.execute(query).scalars().all()
    
    return tickets_schema.jsonify(tickets)

# ASSIGN MECHANIC TO TICKET <----------------- THIS ROUTE IS DEPRECATED BY THE NEW add_mechanic and remove_mechanic ROUTES AND WILL NEED TO BE REMOVED
@tickets_bp.route("/<int:ticket_id>/assign-mechanic/<int:mechanic_id>", methods=['PUT'])
@limiter.limit("30 per hour")
def assign_mechanic(ticket_id, mechanic_id):
    ticket = db.session.get(Ticket, ticket_id)
    if not ticket:
        return jsonify({"error": "Ticket not found."}), 404
    
    mechanic = db.session.get(Mechanic, mechanic_id)
    if not mechanic:
        return jsonify({"error": "Mechanic not found."}), 404
    
    if mechanic in ticket.mechanics:
        return jsonify({"error": "Mechanic already assigned to this ticket."}), 400
    
    ticket.mechanics.append(mechanic)
    db.session.commit()
    
    return jsonify({
        "message": f"Mechanic id: {mechanic_id}, assigned to ticket id: {ticket_id}."
    }), 200

# EDIT MECHANIC(S) ASSOCIATED TO TICKET
@tickets_bp.route("/<int:ticket_id>/edit", methods=['PUT'])
def edit_ticket(ticket_id):
    try:
        ticket_edits = edit_ticket_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    
    query = select(Ticket).where(Ticket.id == ticket_id)
    ticket = db.session.execute(query).scalars().first()
    if not ticket:
        return jsonify({"error": "Ticket not found."}), 404
    
    for mechanic_id in ticket_edits['add_ids']:
        query = select(Mechanic).where(Mechanic.id == mechanic_id)
        mechanic = db.session.execute(query).scalars().first()
        
        if mechanic and mechanic not in ticket.mechanics:
            ticket.mechanics.append(mechanic)
            
    for mechanic_id in ticket_edits['remove_ids']:
        query = select(Mechanic).where(Mechanic.id == mechanic_id)
        mechanic = db.session.execute(query).scalars().first()
        
        if mechanic and mechanic in ticket.mechanics:
            ticket.mechanics.remove(mechanic)
            
    db.session.commit()
    return return_ticket_schema.jsonify(ticket)
    
    
    
    
    
    

# REMOVE MECHANIC FROM TICKET <----------------- THIS ROUTE IS DEPRECATED BY THE NEW add_mechanic and remove_mechanic ROUTES AND WILL NEED TO BE REMOVED
@tickets_bp.route("/<int:ticket_id>/remove-mechanic/<int:mechanic_id>", methods=['PUT'])
@limiter.limit("10 per hour")
def remove_mechanic(ticket_id, mechanic_id):
    ticket = db.session.get(Ticket, ticket_id)
    if not ticket:
        return jsonify({"error": "Ticket not found."}), 404
    
    mechanic = db.session.get(Mechanic, mechanic_id)
    if not mechanic:
        return jsonify({"error": "Mechanic not found."}), 404
    
    if mechanic not in ticket.mechanics:
        return jsonify({"error": "Mechanic is not assigned to this ticket."}), 400
    
    ticket.mechanics.remove(mechanic)
    db.session.commit()
    
    return jsonify({
        "message": f"Mechanic id: {mechanic_id}, removed from ticket id: {ticket_id}."
    }), 200

# GET SPECIFIC TICKET
@tickets_bp.route("/<int:ticket_id>", methods=['GET'])
@limiter.limit("60 per hour")
@cache.cached(timeout=60)
def get_ticket(ticket_id):
    ticket = db.session.get(Ticket, ticket_id)
    
    if ticket:
        return ticket_schema.jsonify(ticket), 200
    return jsonify({"error": "Ticket not found."}), 404

# UPDATE SPECIFIC TICKET
@tickets_bp.route("/<int:ticket_id>", methods=['PUT'])
@limiter.limit("60 per hour")
def update_ticket(ticket_id):
    ticket = db.session.get(Ticket, ticket_id)
    
    if not ticket:
        return jsonify({"error": "Ticket not found."}), 404
    
    try:
        ticket_data = ticket_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    customer = db.session.get(Customer, ticket_data['customer_id'])
    if not customer:
        return jsonify({"error": "Customer not found."}), 404
    
    for key, value in ticket_data.items():
        setattr(ticket, key, value)
        
    db.session.commit()
    return ticket_schema.jsonify(ticket), 200

# DELETE SPECIFIC TICKET <---assignment is saying you don't need to delete a service ticket, becuase "why would you want to, you always want to retain service tickets, but you could've created a wrong one that needs to be deleted (I can see many reasons to need to delete a ticket, so leaving this in here)"
@tickets_bp.route("/<int:ticket_id>", methods=['DELETE'])
@limiter.limit("20 per hour")
def delete_ticket(ticket_id):
    ticket = db.session.get(Ticket, ticket_id)
    
    if not ticket:
        return jsonify({"error": "Ticket not found."}), 404
    
    db.session.delete(ticket)
    db.session.commit()
    return jsonify({"message": f'Ticket id: {ticket_id}, successfully deleted.'}), 200
