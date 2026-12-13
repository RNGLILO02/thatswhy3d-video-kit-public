// Permit only local browser automation and local file serving.
const net=require('node:net');
const connect=net.Socket.prototype.connect;
net.Socket.prototype.connect=function(...args){
 const a=Array.isArray(args[0])?args[0]:args;
 const dest=a[0];
 const host=typeof dest==='object'?dest.host:typeof dest==='number'?a[1]:null;
 if(typeof host==='string' && !['127.0.0.1','localhost','::1'].includes(host)) throw Error('Offline render');
 return connect.apply(this,args);
};
