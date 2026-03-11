from sqlalchemy import create_engine, Column, Integer, String, ForeignKey  #Importing necessary modules from SQLAlchemy
from sqlalchemy.orm import declarative_base, relationship, Session #Importing more modules for ORM and session management

Base = declarative_base() #Creating a base class for our models using the declarative system

class Entity(Base): #Defining the Entity model which inherits from Base
    __tablename__ = 'entity' #Specifying the table name for this model

    id = Column(Integer, primary_key=True) #Defining the id column as an integer and primary key
    name = Column(String, nullable=False, unique=True) #Defining the name column as a string, not nullable, and unique
    dimension = Column(Integer, nullable=False) # 0=vertex, 1=edge, 2=face, 3=volume #Defining the dimension column as an integer and not nullable
    identifier = Column(String, nullable=False) #Defining the identifier column as a string and not nullable

    def __repr__(self): #Defining a method to return a string representation of the Entity object
        return f"<Entity(id={self.id}, name='{self.name}', dimension={self.dimension}, identifier='{self.identifier}')>" #Returning a formatted string with the entity's id, name, dimension, and identifier
    
class Topology(Base): #Defining the Topology model which inherits from Base
    __tablename__ = 'topology' #Specifying the table name for this model

    id = Column(Integer, primary_key=True) #Defining the id column as an integer and primary key
    entity_id = Column(Integer, ForeignKey('entity.id'), nullable=False) #Defining the entity_id column as an integer, foreign key referencing the Entity model, and not nullable
    bound_entity_id = Column(Integer, ForeignKey('entity.id'), nullable=False) #Defining the bound_entity_id column as an integer, foreign key referencing the Entity model, and not nullable
    rel_or = Column(Integer, nullable=True) #Defining the rel orientation column as an integer (+1 or -1) and not nullable

    entity = relationship("Entity", foreign_keys=[entity_id]) #Defining a relationship to the Entity model for the entity_id foreign key
    bound_entity = relationship("Entity", foreign_keys=[bound_entity_id]) #Defining a relationship to the Entity model for the bound_entity_id foreign key


    def __repr__(self): #Defining a method to return a string representation of the Topology object
        return (
            f"<Topology(id={self.id}, name='{self.name}')>" #Returning a formatted string with the topology's id and name
            f"bound_entity_id={self.bound_entity_id}, rel_or={self.rel_or})>" #Continuing the formatted string to include the bound_entity_id and rel_or values
        )
    
def seed_data(session:Session): #Defining a static method to seed the database with initial data
# one face bounded by 4 edges, each edge bounded by 2 vertices
    v1 = Entity(name='v1', dimension=0, identifier='(0, 0, 0)') #Creating an Entity object for vertex 1
    v2 = Entity(name='v2', dimension=0, identifier='(1, 0, 0)') #Creating an Entity object for vertex 2
    v3 = Entity(name='v3', dimension=0, identifier='(1, 1, 0)') #Creating an Entity object for vertex 3
    v4 = Entity(name='v4', dimension=0, identifier='(0, 1, 0)') #Creating an Entity object for vertex 4

    e1 = Entity(name='e1', dimension=1, identifier='v1-v2') #Creating an Entity object for edge 1
    e2 = Entity(name='e2', dimension=1, identifier='v2-v3') #Creating an Entity object for edge 2
    e3 = Entity(name='e3', dimension=1, identifier='v3-v4') #Creating an Entity object for edge 3
    e4 = Entity(name='e4', dimension=1, identifier='v4-v1') #Creating an Entity object for edge 4

    f1 = Entity(name='f1', dimension=2, identifier='e1-e2-e3-e4') #Creating an Entity object for face 1

    session.add_all([v1, v2, v3, v4, e1, e2, e3, e4, f1]) #Adding all the created Entity objects to the session
    session.commit() #Committing the session to save the changes to the database

    topology_rows = [
        Topology(entity_id=e1.id, bound_entity_id=v1.id, rel_or=-1), #Creating a Topology object for edge 1 bounded by vertex 1 with negative orientation
        Topology(entity_id=e1.id, bound_entity_id=v2.id, rel_or=1), #Creating a Topology object for edge 1 bounded by vertex 2 with positive orientation

        Topology(entity_id=e2.id, bound_entity_id=v2.id, rel_or=-1), #Creating a Topology object for edge 2 bounded by vertex 2 with negative orientation
        Topology(entity_id=e2.id, bound_entity_id=v3.id, rel_or=1), #Creating a Topology object for edge 2 bounded by vertex 3 with positive orientation

        Topology(entity_id=e3.id, bound_entity_id=v3.id, rel_or=-1), #Creating a Topology object for edge 3 bounded by vertex 3 with negative orientation
        Topology(entity_id=e3.id, bound_entity_id=v4.id, rel_or=1), #Creating a Topology object for edge 3 bounded by vertex 4 with positive orientation

        Topology(entity_id=e4.id, bound_entity_id=v4.id, rel_or=-1), #Creating a Topology object for edge 4 bounded by vertex 4 with negative orientation
        Topology(entity_id=e4.id, bound_entity_id=v1.id, rel_or=1), #Creating a Topology object for edge 4 bounded by vertex 1 with positive orientation

        Topology(entity_id=f1.id, bound_entity_id=e1.id, rel_or=1), #Creating a Topology object for face 1 bounded by edge 1 with positive orientation
        Topology(entity_id=f1.id, bound_entity_id=e2.id, rel_or=1), #Creating a Topology object for face 1 bounded by edge 2 with positive orientation
        Topology(entity_id=f1.id, bound_entity_id=e3.id, rel_or=1), #Creating a Topology object for face 1 bounded by edge 3 with positive orientation
        Topology(entity_id=f1.id, bound_entity_id=e4.id, rel_or=1), #Creating a Topology object for face 1 bounded by edge 4 with positive orientation
        
    ]
    session.add_all(topology_rows) #Adding all the created Topology objects to the session
    session.commit() #Committing the session to save the changes to the database

def main(): #Defining the main function to set up the database and seed it with data
    engine = create_engine('sqlite:///analysis_topology.db', echo=False) #Creating a SQLAlchemy engine to connect to a SQLite database named topology.db, with echo set to False to disable SQL logging
    Base.metadata.create_all(engine) #Creating all tables defined by the Base metadata in the database

    with Session(engine) as session: #Creating a new session to interact with the database
        # Check if the database is already seeded
        if session.query(Entity).count() == 0: #Checking if there are any Entity records in the database
            seed_data(session) #If there are no Entity records, call the seed_data method to populate the database with initial data
        
        print("\nEntities:") #Printing a header for the entities
        for entity in session.query(Entity).order_by(Entity.dimension, Entity.name): #Querying all Entity records from the database, ordered by dimension and name
            print(entity) #Printing each Entity object

        print("\nEdges bounding face f1:") #Printing a header for the edges bounding face f1
        face = session.query(Entity).filter_by(name='f1').first() #Querying the Entity record for face f1
        rows = session.query(Topology).filter_by(entity_id=face.id).all() #Querying all Topology records where the entity_id matches the id of face f1
        for row in rows: #Iterating through the retrieved Topology records
            bound = session.query(Entity).filter_by(id=row.bound_entity_id).first() #Querying the Entity record for the bound entity in the current Topology record
            print(f"{bound.name} (rel_or={row.rel_or})") #Printing the name of the bound entity and its relative orientation
        
        print("\nVertices bounding edge e1:") #Printing a header for the vertices bounding edge e1
        edge = session.query(Entity).filter_by(name='e1').first() #Querying the Entity record for edge e1
        rows = session.query(Topology).filter_by(entity_id=edge.id).all() #Query
        for row in rows: #Iterating through the retrieved Topology records
            bound = session.query(Entity).filter_by(id=row.bound_entity_id).first() #Querying the Entity record for the bound entity in the current Topology record
            print(f"{bound.name} (rel_or={row.rel_or})") #Printing the name of the bound entity and its relative orientation

if __name__ == "__main__": #Checking if the script is being run directly
    main() #If so, call the main function to execute the program