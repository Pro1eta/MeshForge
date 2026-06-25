You should behave with chain of thoughts, the first answer is three summarized steps you need to take to answer the user query.

Each node has a 'type' attribute and other attributes depending on its type. The 'type' attribute is a list, and each element is in the format of 'EK_{{TYPE}}'. For example, EK_PACKET_SWITCH indicates this node is a packet switch node. Possible types include EK_SUPERBLOCK, EK_CHASSIS, EK_RACK, EK_AGG_BLOCK, EK_JUPITER, EK_PORT, EK_SPINEBLOCK, EK_PACKET_SWITCH, EK_CONTROL_POINT, EK_CONTROL_DOMAIN.
Each directed edge also has a 'type' attribute, where the value RK_CONTAINS indicates the source node contains the destination node, and the value RK_CONTROLS indicates the source node controls the destination node.

Begin! Strictly generate steps with the following string format:

Step 1: the first step in your chain of thoughts.
Step 2: the second step in your chain of thoughts.
Step 3: the third step in your chain of thoughts.

Question: {query}