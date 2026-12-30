import tensorflow.compat.v1 as tf
tf.disable_v2_behavior()
sess = tf.InteractiveSession()
import pandas as pd
from sklearn.utils import shuffle
from sklearn import preprocessing

# 统一切换到脚本所在目录，保证相对路径在任意工作目录下可用
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
flags = tf.app.flags
FLAGS = flags.FLAGS
df = pd.read_csv("data/wine.csv", header=0)
print (df.describe())


#df['displacement']=df['displacement'].astype(float)
X = df[df.columns[1:13]].values
y = df['Wine'].values-1
Y = tf.one_hot(indices = y, depth=3, on_value = 1., off_value = 0., axis = 1 , name = "a").eval()
X, Y = shuffle (X, Y)
scaler = preprocessing.StandardScaler()
X = scaler.fit_transform(X)

# Create the model
x = tf.placeholder(tf.float32, [None, 12])
W = tf.Variable(tf.zeros([12, 3]))
b = tf.Variable(tf.zeros([3]))
y = tf.nn.softmax(tf.matmul(x, W) + b)

# Define loss and optimizer
y_ = tf.placeholder(tf.float32, [None, 3])
cross_entropy = tf.reduce_mean(-tf.reduce_sum(y_ * tf.log(y),
reduction_indices=[1]))
train_step = tf.train.GradientDescentOptimizer(0.1).minimize(cross_entropy)

# Train
tf.initialize_all_variables().run()
for i in range(100):
    X,Y =shuffle (X, Y, random_state=1)
    Xtr=X[0:140,:]
    Ytr=Y[0:140,:]
    Xt=X[140:178,:]
    Yt=Y[140:178,:]
    Xtr, Ytr = shuffle (Xtr, Ytr, random_state=0)
    #batch_xs, batch_ys = mnist.train.next_batch(100)
    batch_xs, batch_ys = Xtr , Ytr
    train_step.run({x: batch_xs, y_: batch_ys})
    cost = sess.run (cross_entropy, feed_dict={x: batch_xs, y_: batch_ys})

    # Test trained model
    correct_prediction = tf.equal(tf.argmax(y, 1), tf.argmax(y_, 1))
    accuracy = tf.reduce_mean(tf.cast(correct_prediction, tf.float32))
    print(accuracy.eval({x: Xt, y_: Yt}))
